# Backtest report

Generated 2026-12-02 09:28 UTC. Not financial advice.

How to read it: `avg/trade` is the average profit per trade AFTER costs. `profit factor` is total wins / total losses (above 1 = profitable). `t` is a confidence score on daily averages; about 2 or more is needed before an edge is believable. An idea shows PASS only if it is profitable in BOTH periods, has t of 2 or more and at least 100 trades in the proof period, at the pessimistic cost level (0.30% intraday, 0.40% swing). The highest cost table (0.60% / 0.80%) is what a Rs 2,000 position pays on Groww (minimum Rs 5 brokerage per order plus GST), so it shows whether the idea could work on a very small account. RANDOM rows are the control: if an idea does not clearly beat them, it has no real edge.

## Intraday ideas (5-minute candles, exit by 15:15)

Entry at the next candle's open after the signal. Stop and target are multiples of ATR.

Days covered: 2026-09-04 to 2026-12-02 (59 days). Learning period: first 35 days; proof period: the rest.

### With 0.15% round-trip cost

| Idea | Exit | Learn: trades | win | avg/trade | profit factor | t | Proof: trades | win | avg/trade | profit factor | t | Result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Momentum chase (old-bot style) | 1.0/1.5 ATR | 1877 | 39% | -0.15% | 0.59 | -8.3 | 1520 | 39% | -0.16% | 0.58 | -7.9 | fail |
| Momentum chase (old-bot style) | 1.5/2.25 ATR | 1877 | 39% | -0.16% | 0.68 | -5.6 | 1520 | 41% | -0.15% | 0.71 | -4.1 | fail |
| Momentum chase (old-bot style) | 2.0/3.0 ATR | 1877 | 39% | -0.17% | 0.70 | -4.5 | 1520 | 41% | -0.13% | 0.77 | -3.1 | fail |
| ORB breakout | 1.0/1.5 ATR | 3794 | 37% | -0.18% | 0.50 | -9.4 | 2969 | 37% | -0.18% | 0.50 | -10.8 | fail |
| ORB breakout | 1.5/2.25 ATR | 3794 | 38% | -0.18% | 0.60 | -6.9 | 2969 | 38% | -0.18% | 0.62 | -7.2 | fail |
| ORB breakout | 2.0/3.0 ATR | 3794 | 38% | -0.19% | 0.64 | -5.3 | 2969 | 40% | -0.16% | 0.71 | -4.7 | fail |
| Oversold bounce | 1.0/1.5 ATR | 3515 | 32% | -0.21% | 0.32 | -7.0 | 2014 | 33% | -0.19% | 0.34 | -10.0 | fail |
| Oversold bounce | 1.5/2.25 ATR | 3515 | 31% | -0.24% | 0.41 | -3.9 | 2014 | 33% | -0.20% | 0.45 | -6.3 | fail |
| Oversold bounce | 2.0/3.0 ATR | 3515 | 31% | -0.27% | 0.44 | -3.7 | 2014 | 34% | -0.21% | 0.50 | -5.0 | fail |
| Pullback in strong stock | 1.0/1.5 ATR | 1917 | 40% | -0.15% | 0.46 | -12.0 | 1659 | 38% | -0.16% | 0.41 | -9.8 | fail |
| Pullback in strong stock | 1.5/2.25 ATR | 1917 | 40% | -0.15% | 0.58 | -6.9 | 1659 | 40% | -0.14% | 0.58 | -5.6 | fail |
| Pullback in strong stock | 2.0/3.0 ATR | 1917 | 41% | -0.13% | 0.70 | -4.4 | 1659 | 42% | -0.12% | 0.70 | -3.5 | fail |
| RANDOM entry (control) | 1.0/1.5 ATR | 13511 | 36% | -0.17% | 0.37 | -16.0 | 9535 | 38% | -0.16% | 0.40 | -18.6 | - |
| RANDOM entry (control) | 1.5/2.25 ATR | 13511 | 36% | -0.18% | 0.49 | -8.9 | 9535 | 38% | -0.16% | 0.53 | -9.1 | - |
| RANDOM entry (control) | 2.0/3.0 ATR | 13511 | 36% | -0.19% | 0.55 | -6.4 | 9535 | 39% | -0.15% | 0.61 | -5.6 | - |
| VWAP reclaim | 1.0/1.5 ATR | 3877 | 35% | -0.18% | 0.37 | -18.1 | 2548 | 40% | -0.15% | 0.42 | -11.5 | fail |
| VWAP reclaim | 1.5/2.25 ATR | 3877 | 35% | -0.20% | 0.47 | -10.9 | 2548 | 40% | -0.15% | 0.56 | -7.3 | fail |
| VWAP reclaim | 2.0/3.0 ATR | 3877 | 36% | -0.19% | 0.56 | -6.6 | 2548 | 40% | -0.14% | 0.64 | -5.1 | fail |

### With 0.30% round-trip cost

| Idea | Exit | Learn: trades | win | avg/trade | profit factor | t | Proof: trades | win | avg/trade | profit factor | t | Result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Momentum chase (old-bot style) | 1.0/1.5 ATR | 1877 | 39% | -0.30% | 0.35 | -16.1 | 1520 | 39% | -0.31% | 0.34 | -15.4 | fail |
| Momentum chase (old-bot style) | 1.5/2.25 ATR | 1877 | 39% | -0.31% | 0.47 | -10.4 | 1520 | 40% | -0.30% | 0.50 | -8.3 | fail |
| Momentum chase (old-bot style) | 2.0/3.0 ATR | 1877 | 38% | -0.32% | 0.52 | -8.0 | 1520 | 39% | -0.28% | 0.58 | -6.4 | fail |
| ORB breakout | 1.0/1.5 ATR | 3794 | 36% | -0.33% | 0.26 | -17.4 | 2969 | 36% | -0.33% | 0.27 | -19.8 | fail |
| ORB breakout | 1.5/2.25 ATR | 3794 | 37% | -0.33% | 0.40 | -12.2 | 2969 | 37% | -0.33% | 0.42 | -12.9 | fail |
| ORB breakout | 2.0/3.0 ATR | 3794 | 37% | -0.34% | 0.46 | -8.8 | 2969 | 38% | -0.31% | 0.51 | -8.5 | fail |
| Oversold bounce | 1.0/1.5 ATR | 3515 | 25% | -0.36% | 0.13 | -14.2 | 2014 | 26% | -0.34% | 0.13 | -18.6 | fail |
| Oversold bounce | 1.5/2.25 ATR | 3515 | 30% | -0.39% | 0.23 | -8.2 | 2014 | 32% | -0.35% | 0.25 | -11.8 | fail |
| Oversold bounce | 2.0/3.0 ATR | 3515 | 29% | -0.42% | 0.29 | -7.3 | 2014 | 31% | -0.36% | 0.31 | -9.3 | fail |
| Pullback in strong stock | 1.0/1.5 ATR | 1917 | 33% | -0.30% | 0.20 | -22.7 | 1659 | 31% | -0.31% | 0.16 | -18.3 | fail |
| Pullback in strong stock | 1.5/2.25 ATR | 1917 | 38% | -0.30% | 0.34 | -12.2 | 1659 | 39% | -0.29% | 0.32 | -10.8 | fail |
| Pullback in strong stock | 2.0/3.0 ATR | 1917 | 39% | -0.28% | 0.45 | -7.7 | 1659 | 39% | -0.27% | 0.44 | -7.3 | fail |
| RANDOM entry (control) | 1.0/1.5 ATR | 13511 | 27% | -0.32% | 0.14 | -29.9 | 9535 | 28% | -0.31% | 0.15 | -35.6 | - |
| RANDOM entry (control) | 1.5/2.25 ATR | 13511 | 35% | -0.33% | 0.27 | -16.3 | 9535 | 37% | -0.31% | 0.28 | -17.4 | - |
| RANDOM entry (control) | 2.0/3.0 ATR | 13511 | 34% | -0.34% | 0.34 | -11.5 | 9535 | 36% | -0.30% | 0.37 | -10.9 | - |
| VWAP reclaim | 1.0/1.5 ATR | 3877 | 29% | -0.33% | 0.14 | -33.3 | 2548 | 32% | -0.30% | 0.15 | -22.6 | fail |
| VWAP reclaim | 1.5/2.25 ATR | 3877 | 34% | -0.35% | 0.26 | -19.0 | 2548 | 38% | -0.30% | 0.30 | -14.4 | fail |
| VWAP reclaim | 2.0/3.0 ATR | 3877 | 34% | -0.34% | 0.35 | -11.5 | 2548 | 37% | -0.29% | 0.40 | -10.2 | fail |

### With 0.60% round-trip cost

| Idea | Exit | Learn: trades | win | avg/trade | profit factor | t | Proof: trades | win | avg/trade | profit factor | t | Result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Momentum chase (old-bot style) | 1.0/1.5 ATR | 1877 | 23% | -0.60% | 0.09 | -31.8 | 1520 | 24% | -0.61% | 0.09 | -30.4 | fail |
| Momentum chase (old-bot style) | 1.5/2.25 ATR | 1877 | 36% | -0.61% | 0.22 | -20.1 | 1520 | 37% | -0.60% | 0.23 | -16.7 | fail |
| Momentum chase (old-bot style) | 2.0/3.0 ATR | 1877 | 34% | -0.62% | 0.29 | -14.9 | 1520 | 36% | -0.58% | 0.32 | -13.1 | fail |
| ORB breakout | 1.0/1.5 ATR | 3794 | 16% | -0.63% | 0.06 | -33.4 | 2969 | 17% | -0.63% | 0.06 | -37.7 | fail |
| ORB breakout | 1.5/2.25 ATR | 3794 | 29% | -0.63% | 0.15 | -22.8 | 2969 | 31% | -0.63% | 0.17 | -24.3 | fail |
| ORB breakout | 2.0/3.0 ATR | 3794 | 32% | -0.64% | 0.22 | -15.8 | 2969 | 34% | -0.61% | 0.26 | -16.2 | fail |
| Oversold bounce | 1.0/1.5 ATR | 3515 | 6% | -0.66% | 0.02 | -28.7 | 2014 | 4% | -0.64% | 0.02 | -35.7 | fail |
| Oversold bounce | 1.5/2.25 ATR | 3515 | 15% | -0.69% | 0.07 | -16.9 | 2014 | 14% | -0.65% | 0.06 | -22.9 | fail |
| Oversold bounce | 2.0/3.0 ATR | 3515 | 22% | -0.72% | 0.11 | -14.7 | 2014 | 21% | -0.66% | 0.11 | -17.8 | fail |
| Pullback in strong stock | 1.0/1.5 ATR | 1917 | 8% | -0.60% | 0.03 | -44.1 | 1659 | 6% | -0.61% | 0.02 | -35.5 | fail |
| Pullback in strong stock | 1.5/2.25 ATR | 1917 | 21% | -0.60% | 0.09 | -22.7 | 1659 | 18% | -0.59% | 0.08 | -21.1 | fail |
| Pullback in strong stock | 2.0/3.0 ATR | 1917 | 30% | -0.58% | 0.18 | -14.5 | 1659 | 28% | -0.57% | 0.15 | -14.7 | fail |
| RANDOM entry (control) | 1.0/1.5 ATR | 13511 | 5% | -0.62% | 0.02 | -57.7 | 9535 | 5% | -0.61% | 0.02 | -69.6 | - |
| RANDOM entry (control) | 1.5/2.25 ATR | 13511 | 15% | -0.63% | 0.06 | -31.2 | 9535 | 15% | -0.61% | 0.07 | -33.9 | - |
| RANDOM entry (control) | 2.0/3.0 ATR | 13511 | 24% | -0.64% | 0.12 | -21.8 | 9535 | 24% | -0.60% | 0.13 | -21.6 | - |
| VWAP reclaim | 1.0/1.5 ATR | 3877 | 5% | -0.63% | 0.02 | -63.6 | 2548 | 5% | -0.60% | 0.01 | -44.9 | fail |
| VWAP reclaim | 1.5/2.25 ATR | 3877 | 16% | -0.65% | 0.06 | -35.0 | 2548 | 18% | -0.60% | 0.06 | -28.7 | fail |
| VWAP reclaim | 2.0/3.0 ATR | 3877 | 26% | -0.64% | 0.12 | -21.3 | 2548 | 27% | -0.59% | 0.13 | -20.5 | fail |


## Swing ideas (daily candles, held several days)

Entry at the next day's open. Stocks above their 200-day average, traded > Rs 10 crore/day.

Days covered: 2022-09-20 to 2026-11-30 (1035 days). Learning period: first 621 days; proof period: the rest.

### With 0.25% round-trip cost

| Idea | Exit | Learn: trades | win | avg/trade | profit factor | t | Proof: trades | win | avg/trade | profit factor | t | Result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RANDOM uptrend entry, breakout-style exit (control) | - | 1405 | 36% | +2.02% | 1.62 | +4.1 | 866 | 28% | -0.10% | 0.97 | +0.6 | - |
| RANDOM uptrend entry, dip-style exit (control) | - | 4779 | 51% | -0.31% | 0.80 | -3.3 | 2610 | 52% | -0.31% | 0.79 | -2.1 | - |
| Swing: 55-day-high breakout | - | 2863 | 42% | +2.62% | 1.68 | +5.2 | 1785 | 36% | +0.03% | 1.01 | +0.2 | fail |
| Swing: oversold dip in uptrend (RSI2<10) | - | 8087 | 59% | +0.03% | 1.02 | -0.5 | 4474 | 61% | +0.07% | 1.05 | -1.0 | fail |

### With 0.40% round-trip cost

| Idea | Exit | Learn: trades | win | avg/trade | profit factor | t | Proof: trades | win | avg/trade | profit factor | t | Result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RANDOM uptrend entry, breakout-style exit (control) | - | 1405 | 36% | +1.87% | 1.56 | +3.7 | 866 | 27% | -0.25% | 0.93 | +0.3 | - |
| RANDOM uptrend entry, dip-style exit (control) | - | 4779 | 49% | -0.46% | 0.71 | -5.0 | 2610 | 49% | -0.46% | 0.70 | -3.5 | - |
| Swing: 55-day-high breakout | - | 2863 | 41% | +2.47% | 1.63 | +4.8 | 1785 | 35% | -0.12% | 0.97 | -0.1 | fail |
| Swing: oversold dip in uptrend (RSI2<10) | - | 8087 | 57% | -0.12% | 0.93 | -2.0 | 4474 | 59% | -0.08% | 0.94 | -2.3 | fail |

### With 0.80% round-trip cost

| Idea | Exit | Learn: trades | win | avg/trade | profit factor | t | Proof: trades | win | avg/trade | profit factor | t | Result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RANDOM uptrend entry, breakout-style exit (control) | - | 1405 | 34% | +1.47% | 1.41 | +2.8 | 866 | 26% | -0.65% | 0.82 | -0.3 | - |
| RANDOM uptrend entry, dip-style exit (control) | - | 4779 | 42% | -0.86% | 0.53 | -9.5 | 2610 | 42% | -0.86% | 0.50 | -7.3 | - |
| Swing: 55-day-high breakout | - | 2863 | 40% | +2.07% | 1.50 | +3.8 | 1785 | 33% | -0.52% | 0.87 | -1.1 | fail |
| Swing: oversold dip in uptrend (RSI2<10) | - | 8087 | 51% | -0.52% | 0.73 | -5.7 | 4474 | 52% | -0.48% | 0.71 | -5.5 | fail |


## Verdict

No idea passed. None showed a profit that is both consistent across the two periods and clearly better than chance after costs. Do not trade real money on any of these.

## Cautions

- About 22 combinations were tried. Test enough ideas and some will pass by luck, so a PASS here means 'worth watching live with paper trades for several weeks', not 'safe to trade'.
- The intraday data covers only about 60 trading days (Yahoo's limit) and one market mood. Swing data covers 5 years.
- Real fills are worse than this test assumes in fast markets, and a flat brokerage fee can be far bigger than 0.30% on a small position.
- Past results do not guarantee future results. No method here can promise a fixed hit rate.
