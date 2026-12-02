"""
NSE strategy backtest. Run it in GitHub Actions (backtest.yml) - it needs internet access to Yahoo and NSE.

It tests several trading ideas on past data and tells you honestly whether any of them made money:
  * INTRADAY: 60 days of 5-minute candles for the Nifty 500 (Yahoo's limit for 5-minute data).
  * SWING:    5 years of daily candles (buy, hold a few days to weeks).

Rules that keep the test honest:
  * A signal is seen at the CLOSE of a candle; the trade enters at the NEXT candle's open (no looking ahead).
  * Stops are checked before targets inside the same candle (the pessimistic choice).
  * Costs are charged on every trade, at two levels (normal and pessimistic).
  * Every idea is compared with a RANDOM-ENTRY control that uses the same exits.
  * The data is split: the first part is where an idea may look good, the LAST part is where it must prove itself.
  * Results are judged on profit after costs, not on win rate (a high win rate with big losses still loses money).

Usage:  python backtest.py            full run (needs internet)
        python backtest.py --selftest unit tests of the simulator + a run on random-walk data (no internet)
Output: backtest_report.md (also printed)
"""
import io
import os
import sys
import time
import random
import datetime as dt

import numpy as np
import pandas as pd

IST = "Asia/Kolkata"
EXITS = [(1.0, 1.5), (1.5, 2.25), (2.0, 3.0)]      # (stop, target) in multiples of ATR, intraday
INTRA_COSTS = [0.15, 0.30, 0.60]                    # round-trip cost in percent of the trade value
SWING_COSTS = [0.25, 0.40, 0.80]                    # (0.60 / 0.80 = what a Rs 2,000 position pays on Groww)
PASS_COST = {0.30: "intraday", 0.40: "swing"}       # the cost level at which an idea must still be profitable
MIN_TURNOVER = 1e8                                  # Rs 10 crore traded the previous day
MIN_PRICE = 30
IS_FRACTION = 0.6                                   # first 60% of days = "learning" period, rest = "proof" period
LAST_ENTRY_K = 57                                   # last signal candle: 14:00
EXIT_K = 72                                         # 15:15 candle
REPORT = "backtest_report.md"


# ------------------------------------------------------------------ data
def get_universe():
    import requests
    url = "https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    return [s.strip() + ".NS" for s in df["Symbol"]]


def download(tickers, **kw):
    import yfinance as yf
    out = {}
    for i in range(0, len(tickers), 50):
        batch = tickers[i:i + 50]
        raw = None
        for attempt in range(3):
            try:
                raw = yf.download(batch, group_by="ticker", threads=True, progress=False, auto_adjust=False, **kw)
                break
            except Exception as e:  # noqa
                print("download retry", i, e)
                time.sleep(5 * (attempt + 1))
        if raw is None or raw.empty:
            continue
        for t in batch:
            try:
                x = raw[t] if isinstance(raw.columns, pd.MultiIndex) else raw
                x = x[["Open", "High", "Low", "Close", "Volume"]].dropna(how="all")
            except Exception:
                continue
            if len(x) > 50:
                out[t] = x
        print(f"downloaded {min(i + 50, len(tickers))}/{len(tickers)} ({len(out)} usable)")
        time.sleep(1)
    return out


# ------------------------------------------------------------------ indicators
def prep_intraday(x):
    x = x[["Open", "High", "Low", "Close", "Volume"]].copy()
    idx = x.index
    idx = idx.tz_localize("UTC") if idx.tz is None else idx
    x.index = idx.tz_convert(IST)
    x = x[(x.index.time >= dt.time(9, 15)) & (x.index.time <= dt.time(15, 25))]
    x = x.dropna(subset=["Close"])
    x["date"] = x.index.date
    pv = (x.High + x.Low + x.Close) / 3 * x.Volume
    g = x.assign(pv=pv).groupby("date")
    x["vwap"] = g.pv.cumsum() / g.Volume.cumsum().replace(0, np.nan)
    pc = x.Close.shift()
    tr = pd.concat([x.High - x.Low, (x.High - pc).abs(), (x.Low - pc).abs()], axis=1).max(axis=1)
    x["atr"] = tr.ewm(span=14, adjust=False).mean()
    x["ema"] = x.Close.ewm(span=21, adjust=False).mean()
    d = x.Close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    x["rsi"] = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    return x


# ------------------------------------------------------------------ intraday signals (a = dict of numpy arrays for one day)
def vol_ratio(a, k, n=10):
    base = a["v"][max(0, k - n):k]
    return a["v"][k] / base.mean() if len(base) and base.mean() > 0 else 0.0


def sig_orb(a):
    """Opening-range breakout: close above the first 30-minute high, above VWAP, on volume. Before 11:00."""
    orh = a["h"][:6].max()
    for k in range(6, 22):
        if a["c"][k] > orh and a["c"][k] > a["vwap"][k] and vol_ratio(a, k) >= 1.5:
            return k


def sig_chase(a):
    """Momentum chase, similar to the old bot: up 1%+ in 30 minutes, above VWAP and EMA, 3-candle volume 2x."""
    for k in range(6, 40):
        base = a["v"][:max(1, k - 2)].mean()
        if (a["c"][k] / a["c"][k - 6] - 1 >= 0.01 and a["c"][k] > a["vwap"][k] and a["c"][k] > a["ema"][k]
                and base > 0 and a["v"][k - 2:k + 1].mean() >= 2 * base):
            return k


def sig_pullback(a):
    """Strong stock (up 1.5%+ from open at some point) dips to its EMA, then a green candle closes above the prior high."""
    for k in range(12, 55):
        if (a["h"][:k].max() / a["o"][0] - 1 >= 0.015 and a["c"][k] > a["vwap"][k]
                and a["l"][k - 1] <= a["ema"][k - 1] + 0.3 * a["atr"][k - 1] and a["c"][k - 1] < a["o"][k - 1]
                and a["c"][k] > a["o"][k] and a["c"][k] > a["h"][k - 1]):
            return k


def sig_oversold(a):
    """Oversold bounce: RSI<30 and well under VWAP, then a green reversal candle that closes above the prior high."""
    for k in range(10, 57):
        if (a["rsi"][k - 1] < 30 and a["c"][k - 1] < a["vwap"][k - 1] - 1.5 * a["atr"][k - 1]
                and a["c"][k] > a["o"][k] and a["c"][k] > a["h"][k - 1]):
            return k


def sig_vwap_reclaim(a):
    """Under VWAP for 6 candles, then closes back above it on volume."""
    for k in range(12, 57):
        if ((a["c"][k - 6:k] < a["vwap"][k - 6:k]).all() and a["c"][k] > a["vwap"][k] and vol_ratio(a, k) >= 1.5):
            return k


def make_random(seed):
    def sig_random(a):
        r = random.Random(seed + len(a["c"]) * 7919 + int(a["c"][0] * 100))
        return r.randint(6, LAST_ENTRY_K)
    return sig_random


INTRA_SIGNALS = {
    "ORB breakout": sig_orb,
    "Momentum chase (old-bot style)": sig_chase,
    "Pullback in strong stock": sig_pullback,
    "Oversold bounce": sig_oversold,
    "VWAP reclaim": sig_vwap_reclaim,
    "RANDOM entry (control)": make_random(1),
}


def sim_intraday(a, k, stop_atr, tgt_atr):
    """Enter at the open of candle k+1. Returns (gross %, result, candles held) or None."""
    e = k + 1
    end = min(len(a["c"]) - 1, EXIT_K)
    if e >= end:
        return None
    entry = a["o"][e]
    atr = a["atr"][k]
    if not (entry > 0) or not (atr > 0) or atr / entry < 0.0015:
        return None
    stop, tgt = entry - stop_atr * atr, entry + tgt_atr * atr
    for j in range(e, end + 1):
        if a["l"][j] <= stop:
            return (stop / entry - 1) * 100, "STOP", j - e
        if a["h"][j] >= tgt:
            return (tgt / entry - 1) * 100, "TARGET", j - e
    return (a["c"][end] / entry - 1) * 100, "TIME", end - e


def run_intraday(data):
    rows = []
    total = len(data)
    for n, (sym, raw) in enumerate(data.items(), 1):
        try:
            x = prep_intraday(raw)
        except Exception as e:  # noqa
            print("skip", sym, e)
            continue
        turn = (x.Close * x.Volume).groupby(x.date).sum()
        prev_turn = turn.shift()
        for day, d in x.groupby("date"):
            if len(d) < 60 or not (prev_turn.get(day, 0) >= MIN_TURNOVER) or d.Close.iloc[0] < MIN_PRICE:
                continue
            a = {"o": d.Open.to_numpy(float), "h": d.High.to_numpy(float), "l": d.Low.to_numpy(float),
                 "c": d.Close.to_numpy(float), "v": d.Volume.to_numpy(float), "vwap": d.vwap.to_numpy(float),
                 "ema": d.ema.to_numpy(float), "rsi": d.rsi.to_numpy(float), "atr": d.atr.to_numpy(float)}
            for name, fn in INTRA_SIGNALS.items():
                try:
                    k = fn(a)
                except Exception:
                    k = None
                if k is None or k > LAST_ENTRY_K:
                    continue
                for stop_atr, tgt_atr in EXITS:
                    res = sim_intraday(a, k, stop_atr, tgt_atr)
                    if res:
                        rows.append((name, f"{stop_atr}/{tgt_atr} ATR", str(day), sym, k, res[0], res[1], res[2]))
        if n % 100 == 0:
            print(f"intraday processed {n}/{total}")
    return pd.DataFrame(rows, columns=["strategy", "exit", "date", "stock", "k", "gross", "result", "held"])


# ------------------------------------------------------------------ swing (daily candles)
def prep_daily(x):
    x = x[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"]).copy()
    x.index = pd.to_datetime(x.index).tz_localize(None)
    c = x.Close
    x["sma5"], x["sma50"], x["sma200"] = c.rolling(5).mean(), c.rolling(50).mean(), c.rolling(200).mean()
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=0.5, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
    x["rsi2"] = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    x["hi55"] = x.High.rolling(55).max().shift()
    x["lo10"] = x.Low.rolling(10).min().shift()
    x["turn"] = (c * x.Volume).rolling(20).mean()
    return x


def swing_exit_mean_rev(x, e):
    """Exit when the close is above the 5-day average, after 7 days, or at an 8% stop."""
    entry = x.Open.iloc[e]
    for j in range(e, min(e + 7, len(x) - 1) + 1):
        if x.Low.iloc[j] <= entry * 0.92:
            return j, entry * 0.92
        if j > e and x.Close.iloc[j] > x.sma5.iloc[j]:
            return j, x.Close.iloc[j]
    j = min(e + 7, len(x) - 1)
    return j, x.Close.iloc[j]


def swing_exit_breakout(x, e):
    """Exit on a close under the prior 10-day low, after 40 days, or at a 10% stop."""
    entry = x.Open.iloc[e]
    for j in range(e, min(e + 40, len(x) - 1) + 1):
        if x.Low.iloc[j] <= entry * 0.90:
            return j, entry * 0.90
        if j > e and x.Close.iloc[j] < x.lo10.iloc[j]:
            return j, x.Close.iloc[j]
    j = min(e + 40, len(x) - 1)
    return j, x.Close.iloc[j]


def run_swing(data):
    rows = []
    rng = random.Random(5)
    for sym, raw in data.items():
        try:
            x = prep_daily(raw)
        except Exception:
            continue
        if len(x) < 260:
            continue
        ok = (x.Close >= MIN_PRICE) & (x.turn >= MIN_TURNOVER) & (x.Close > x.sma200)
        sigs = {
            "Swing: oversold dip in uptrend (RSI2<10)": (ok & (x.rsi2 < 10), swing_exit_mean_rev),
            "Swing: 55-day-high breakout": (ok & (x.Close > x.hi55), swing_exit_breakout),
            "RANDOM uptrend entry, dip-style exit (control)": (ok & pd.Series([rng.random() < 0.03 for _ in range(len(x))], index=x.index), swing_exit_mean_rev),
            "RANDOM uptrend entry, breakout-style exit (control)": (ok & pd.Series([rng.random() < 0.01 for _ in range(len(x))], index=x.index), swing_exit_breakout),
        }
        for name, (mask, exit_fn) in sigs.items():
            m = mask.to_numpy()
            i = 0
            while i < len(x) - 2:
                if m[i]:
                    e = i + 1
                    j, px = exit_fn(x, e)
                    entry = x.Open.iloc[e]
                    if entry > 0:
                        rows.append((name, "-", str(x.index[i].date()), sym, e, (px / entry - 1) * 100,
                                     "", j - e))
                    i = j + 1
                else:
                    i += 1
    return pd.DataFrame(rows, columns=["strategy", "exit", "date", "stock", "k", "gross", "result", "held"])


# ------------------------------------------------------------------ statistics and report
def stats(g, cost):
    net = g["gross"] - cost
    n = len(net)
    if n == 0:
        return None
    daily = net.groupby(g["date"]).mean()
    t = daily.mean() / (daily.std() / np.sqrt(len(daily))) if len(daily) > 2 and daily.std() > 0 else 0.0
    wins, losses = net[net > 0].sum(), -net[net <= 0].sum()
    return {"n": n, "win": 100 * (net > 0).mean(), "avg": net.mean(), "med": net.median(),
            "pf": wins / losses if losses > 0 else float("inf"), "t": t, "days": len(daily)}


def fmt(s):
    if s is None:
        return "| - | - | - | - | - |"
    return f"| {s['n']} | {s['win']:.0f}% | {s['avg']:+.2f}% | {s['pf']:.2f} | {s['t']:+.1f} |"


def split_dates(df):
    dates = sorted(df["date"].unique())
    cut = dates[int(len(dates) * IS_FRACTION)] if dates else ""
    return df[df["date"] < cut], df[df["date"] >= cut], dates


def build_report(df, costs, title, note):
    lines = [f"## {title}", "", note, ""]
    if df.empty:
        return "\n".join(lines + ["No trades were generated.", ""]), []
    learn, proof, dates = split_dates(df)
    lines.append(f"Days covered: {dates[0]} to {dates[-1]} ({len(dates)} days). Learning period: first {len(dates[:int(len(dates) * IS_FRACTION)])} days; proof period: the rest.\n")
    passes = []
    for c in costs:
        lines += [f"### With {c:.2f}% round-trip cost", "",
                  "| Idea | Exit | Learn: trades | win | avg/trade | profit factor | t | Proof: trades | win | avg/trade | profit factor | t | Result |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for (name, ex), g in df.groupby(["strategy", "exit"]):
            sl, sp = stats(g[g.index.isin(learn.index)], c), stats(g[g.index.isin(proof.index)], c)
            ctrl = "control" in name
            verdict = "-"
            if not ctrl and sl and sp:
                good = sl["avg"] > 0 and sp["avg"] > 0 and sp["t"] >= 2 and sp["n"] >= 100
                verdict = "PASS" if good else "fail"
                if good and c in PASS_COST:
                    passes.append((name, ex, sp))
            lines.append(f"| {name} | {ex} " + fmt(sl) + fmt(sp)[1:] + f" {verdict} |")
        lines.append("")
    lines.append("")
    return "\n".join(lines), passes


def main_report(intra, swing):
    parts = ["# Backtest report", "",
             f"Generated {dt.datetime.now().strftime('%Y-%m-%d %H:%M')} UTC. Not financial advice.", "",
             "How to read it: `avg/trade` is the average profit per trade AFTER costs. `profit factor` is total wins / total losses "
             "(above 1 = profitable). `t` is a confidence score on daily averages; about 2 or more is needed before an edge is believable. "
             "An idea shows PASS only if it is profitable in BOTH periods, has t of 2 or more and at least 100 trades in the proof period, "
             "at the pessimistic cost level (0.30% intraday, 0.40% swing). The highest cost table (0.60% / 0.80%) is what a Rs 2,000 position "
             "pays on Groww (minimum Rs 5 brokerage per order plus GST), so it shows whether the idea could work on a very small account. RANDOM rows are the control: if an idea does not clearly beat them, it has no real edge.", ""]
    r1, p1 = build_report(intra, INTRA_COSTS, "Intraday ideas (5-minute candles, exit by 15:15)",
                          "Entry at the next candle's open after the signal. Stop and target are multiples of ATR.")
    r2, p2 = build_report(swing, SWING_COSTS, "Swing ideas (daily candles, held several days)",
                          "Entry at the next day's open. Stocks above their 200-day average, traded > Rs 10 crore/day.")
    parts += [r1, r2]
    passes = p1 + p2
    parts += ["## Verdict", ""]
    if passes:
        parts.append("Ideas that passed ALL tests (still not proof - see cautions):")
        for name, ex, sp in passes:
            parts.append(f"- {name} ({ex}): proof period {sp['n']} trades, win {sp['win']:.0f}%, avg {sp['avg']:+.2f}%/trade, t {sp['t']:+.1f}")
    else:
        parts.append("No idea passed. None showed a profit that is both consistent across the two periods and clearly "
                     "better than chance after costs. Do not trade real money on any of these.")
    n_tests = intra.groupby(["strategy", "exit"]).ngroups + swing.groupby(["strategy", "exit"]).ngroups if not intra.empty and not swing.empty else 0
    parts += ["",
              "## Cautions", "",
              f"- About {n_tests} combinations were tried. Test enough ideas and some will pass by luck, so a PASS here means "
              "'worth watching live with paper trades for several weeks', not 'safe to trade'.",
              "- The intraday data covers only about 60 trading days (Yahoo's limit) and one market mood. Swing data covers 5 years.",
              "- Real fills are worse than this test assumes in fast markets, and a flat brokerage fee can be far bigger than 0.30% on a small position.",
              "- Past results do not guarantee future results. No method here can promise a fixed hit rate."]
    return "\n".join(parts) + "\n"


# ------------------------------------------------------------------ self test
def selftest():
    fails = 0

    def check(name, cond):
        nonlocal fails
        print(("PASS  " if cond else "FAIL  ") + name)
        fails += (not cond)

    def day(opens, highs, lows, closes, atr=1.0):
        n = len(closes)
        return {"o": np.array(opens, float), "h": np.array(highs, float), "l": np.array(lows, float),
                "c": np.array(closes, float), "v": np.ones(n), "atr": np.full(n, atr)}

    n = 20
    flat = [100.0] * n
    # signal at k=2 -> enters at open of candle 3 (price 100)
    a = day(flat, [100.4] * n, [99.6] * n, flat)
    r = sim_intraday(a, 2, 1.0, 1.5)
    check("flat day -> time exit near 0%", r and r[1] == "TIME" and abs(r[0]) < 1e-9)
    h = [100.4] * n; h[5] = 101.6
    r = sim_intraday(day(flat, h, [99.6] * n, flat), 2, 1.0, 1.5)
    check("target hit -> +1.5%", r and r[1] == "TARGET" and abs(r[0] - 1.5) < 1e-9)
    lo = [99.6] * n; lo[5] = 98.9
    r = sim_intraday(day(flat, [100.4] * n, lo, flat), 2, 1.0, 1.5)
    check("stop hit -> -1.0%", r and r[1] == "STOP" and abs(r[0] + 1.0) < 1e-9)
    h2, lo2 = [100.4] * n, [99.6] * n; h2[5] = 101.6; lo2[5] = 98.9
    r = sim_intraday(day(flat, h2, lo2, flat), 2, 1.0, 1.5)
    check("stop and target in the same candle -> stop wins (pessimistic)", r and r[1] == "STOP")
    op = list(flat); op[3] = 105.0
    r = sim_intraday(day(op, [105.4] * n, [104.6] * n, [105.0] * n), 2, 1.0, 1.5)
    check("entry uses the NEXT candle's open (105), not the signal close (100)", r and abs(r[0]) < 1e-9)
    check("no trade when there is no next candle", sim_intraday(day(flat, flat, flat, flat), n - 1, 1, 1.5) is None)
    check("tiny ATR is skipped", sim_intraday(day(flat, flat, flat, flat, atr=0.01), 2, 1, 1.5) is None)

    # stats sanity
    g = pd.DataFrame({"gross": [1.0, -1.0, 2.0, -0.5] * 30, "date": [f"d{i // 4}" for i in range(120)]})
    s = stats(g, 0.15)
    check("stats: n and cost are applied", s["n"] == 120 and abs(s["avg"] - (0.375 - 0.15)) < 1e-9)

    # whole pipeline on random walks: nothing should show a real edge
    print("\nrandom-walk pipeline run (expect no PASS)")
    rng = np.random.default_rng(1)
    data_i, data_d = {}, {}
    days = pd.bdate_range("2026-09-01", periods=60)
    for s_i in range(25):
        frames = []
        p = 200.0
        for d in days:
            ts = pd.date_range(f"{d.date()} 09:15", periods=75, freq="5min", tz=IST)
            r_ = rng.normal(0, 0.0015, 75)
            c = p * np.exp(np.cumsum(r_))
            o = np.concatenate([[p], c[:-1]])
            hi, lo_ = np.maximum(o, c) * 1.0008, np.minimum(o, c) * 0.9992
            vol = rng.integers(20000, 60000, 75)
            frames.append(pd.DataFrame({"Open": o, "High": hi, "Low": lo_, "Close": c, "Volume": vol}, index=ts.tz_convert("UTC")))
            p = c[-1]
        data_i[f"S{s_i}.NS"] = pd.concat(frames)
        dd = pd.bdate_range("2021-06-01", periods=1300)
        c = 200 * np.exp(np.cumsum(rng.normal(0.0002, 0.015, len(dd))))
        o = np.concatenate([[200], c[:-1]])
        data_d[f"S{s_i}.NS"] = pd.DataFrame({"Open": o, "High": np.maximum(o, c) * 1.01, "Low": np.minimum(o, c) * 0.99,
                                             "Close": c, "Volume": rng.integers(2e5, 6e5, len(dd))}, index=dd)
    intra, swing = run_intraday(data_i), run_swing(data_d)
    print("intraday trades:", len(intra), "| swing trades:", len(swing))
    check("pipeline produced intraday trades for several ideas", intra.strategy.nunique() >= 4)
    check("pipeline produced swing trades", swing.strategy.nunique() >= 3)
    rep = main_report(intra, swing)
    check("random walks: no idea passes", "No idea passed" in rep)
    rnd = intra[intra.strategy.str.contains("RANDOM")]
    s = stats(rnd, 0.0)
    print(f"random control, gross avg per trade on random walks: {s['avg']:+.3f}% (should be close to 0)")
    check("random control has no strong gross edge", abs(s["avg"]) < 0.15)
    open("selftest_report.md", "w").write(rep)
    print("\nfailures:", fails)
    sys.exit(1 if fails else 0)


# ------------------------------------------------------------------ main
def main():
    if "--selftest" in sys.argv:
        selftest()
        return
    tickers = get_universe()
    print("universe:", len(tickers))
    print("downloading 5-minute data (60 days)...")
    intra_data = download(tickers, period="60d", interval="5m")
    print("downloading daily data (5 years)...")
    daily_data = download(tickers, period="5y", interval="1d")
    print("running intraday ideas...")
    intra = run_intraday(intra_data)
    print("running swing ideas...")
    swing = run_swing(daily_data)
    report = main_report(intra, swing)
    open(REPORT, "w").write(report)
    print(report)


if __name__ == "__main__":
    main()
