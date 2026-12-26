# Tantra Capital Markets & Quantitative Trading — The Feynman Edition

> *"The first principle is that you must not fool yourself — and you are the
> easiest person to fool."* — Richard P. Feynman

Welcome to the **Tantra Capital Markets & Quantitative Trading Course Book**.
This book takes a motivated learner — starting as early as a Class 12 passout
with basic arithmetic and zero prior finance — and builds genuine, institutional-grade
mastery across **instruments, macroeconomics (GDP, inflation, bonds), fundamental
valuation, technical analysis, quantitative research, and ITPM-style long-short
portfolio management**, while maintaining full alignment with the Indian and
international certification ladder (**NISM Series VIII, NISM Series XV, CFTe I/II,
and CMT**).

## Why this book is rewritten around the Feynman Way

Most finance textbooks fail learners in the same predictable way: they drop a
wall of acronyms (`WACC`, `YTM`, `DV01`, `CVaR`, `beta-neutral`, `SLBM`, `DSR`)
and tell you to memorize formulas for a multiple-choice exam. The moment a live
market behaves differently from the textbook diagram, memorized formulas shatter.

This book flips the method completely. Every single chapter runs on the
**4-Step Feynman Loop** (explained in full in
[The Feynman Way of Learning](feynman-method.md)):

1. **Plain-English Mental Model ("Explain It Like I'm 12")** — Before you see a
   single Greek letter or acronym, we build a concrete physical or everyday
   picture of the mechanism.
2. **Derive the Engine from Scratch** — We build every formula step by step so
   you know *why* each term is there, then verify it numerically in Python using
   exact `decimal.Decimal` arithmetic (never floating-point guesses).
3. **Break the Model** — We deliberately attack our own analogy: where does
   duration fail (convexity)? Why does a "great GDP print" sometimes crash
   stocks? Why do retail traders lose money copying textbook indicators? Why do
   backtests lie?
4. **Blank-Page Teach-Back & Tantra Verification Lab** — You close the book,
   teach the idea back on blank paper to expose any fuzzy spots, and run a
   reproducible lab on the **Tantra platform** to prove the math on real data
   structures.

## The Five Pillars Integrated Here

| Pillar | What you master | Parts |
|---|---|---|
| **1. Instruments & Market Plumbing** | Equities, corporate actions, T-bills, G-secs, corporate bonds, hybrids, mutual funds/NAV, ETFs, REITs/InvITs, commodities, FX, derivatives, and short-selling vehicles (F&O / SLBM). | Part I |
| **2. Macro Engine (GDP, Inflation & Bonds)** | GDP (`C+I+G+X-M`), nominal vs real deflators, output gap, **rate-of-change (second derivative)**, IIP, PMI, RBI/Fed policy, bond pricing, YTM, duration, convexity, yield curves, credit spreads, and the 4 cross-asset macro regimes. | Part II |
| **3. Fundamental & Technical Craft** | 3-statement accounting & forensics, DuPont/ROIC, TVM/WACC/CAPM, DDM/DCF/EV-EBITDA/SOTP modeling, plus full CFTe I/II chart structure, candlestick context, indicator math, and execution discipline. | Parts III–IV |
| **4. Quantitative Analysis** | Fat tails, skewness/kurtosis, OLS/ANOVA, time-series stationarity & cointegration, factor investing (Fama-MacBeth, IC/IR, Fundamental Law), anti-overfitting backtesting (walk-forward, Monte Carlo, Deflated Sharpe), VaR/CVaR, Kelly, and Risk Parity. | Part V |
| **5. ITPM Process & Long-Short Portfolio Management** | Retail vs institutional edge, 1–3 month+ macro-to-micro trade generation, separating alpha from beta, gross/net/beta-neutral long-short books, pairs & relative value, volatility-adjusted sizing, correlation control, and attribution. | Part VI |
| **6. Derivatives, Governance & Capstones** | Futures carry/basis, options payoffs/put-call parity/Black-Scholes/Greeks, portfolio hedging, institutional research reports, SEBI ethics/compliance, specialization capstones, and exam sprints. | Parts VII–VIII |

## Program Architecture at a Glance

```
Front Matter  ──▶  Part I: Instruments & Plumbing
                        │
                        ▼
                   Part II: Macro Engine (GDP, Inflation, Bonds, Cross-Asset)
                        │
           ┌────────────┴────────────┐
           ▼                         ▼
Part III: Fundamentals       Part IV: Technicals & Execution
     & Valuation                 (CFTe I/II Core)
           └────────────┬────────────┘
                        ▼
                   Part V: Quantitative Analysis & Systematic Research
                        │
                        ▼
                   Part VI: ITPM Process & Long-Short Portfolio Management
                        │
                        ▼
                   Part VII: Derivatives, Hedging, Reports & SEBI Governance
                        │
                        ▼
                   Part VIII: Capstones, Certification Sprints & Appendices
```

## Regulatory & Trading Honesty

- **No real money is risked in this course.** Every trade is simulated in
  Tantra's deterministic `PaperSession` or verified backtest harness.
- **No promises of easy income.** Anyone selling guaranteed market returns is
  selling a fantasy. This book sells *process, mathematical clarity, risk
  discipline, and verifiable work products*.
- **Indian registration caveat.** NISM **examinations** (Series VIII, XV, V-A,
  X-A) are open to Class 12 passouts, while SEBI **registration** as a Research
  Analyst, Investment Advisor, or Portfolio Manager requires a graduate degree
  plus statutory qualifications. See [Career Pathways](../p8-capstones-appendices/05-career-pathways.md)
  for immediate roles and the degree-upgrade path.

## How to Start Today

1. Read [The Feynman Way of Learning](feynman-method.md) and buy a blank
   physical notebook (your **Feynman Notebook**).
2. Complete the Week-0 audit in [Prerequisites, Study Rhythm & Assessment](prerequisites-assessment.md).
3. Configure your exact-Decimal workspace in [Tantra Platform & Lab Setup](tantra-environment.md).
4. Begin [Chapter 1.1 — Money, Compounding, Logs & Exact Decimal Math](../p1-foundations/01-math-compounding.md).

**Next:** [The Feynman Way of Learning](feynman-method.md)
