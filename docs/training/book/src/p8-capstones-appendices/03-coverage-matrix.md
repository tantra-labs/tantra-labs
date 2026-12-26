# 8.3 — Master Coverage Matrix (SEBI/NISM, CFTe, Quant & ITPM)

This appendix is the **zero-orphan traceability map** for the entire curriculum. Every institutional competency—across ITPM Long-Short Portfolio Management, Quantitative Finance, the 39-chapter NIFM Research Analyst curriculum, the 70-topic IFMC NISM Series XV prep syllabus, the NISM PGP (PM + IA + RA) program, and IFTA CFTe I/II & CMT—is linked directly to its exact chapter in this book.

Use this matrix before an exam sprint, during capstone auditing, or when preparing for a role-specific interview.

---

## 1. ITPM & Long-Short Portfolio Management Matrix

| # | Institutional Competency | Exact Book Chapter(s) | Core Mastery Deliverable |
| :-: | :--- | :--- | :--- |
| 1 | Retail traps, brokerage incentives & institutional expectancy | [6.1](../p6-itpm-long-short/01-retail-vs-institutional-mindset.md) | Positive-EV payoff & win-rate frontier |
| 2 | Leading macro indicators & Rate-of-Change (RoC) dynamics | [2.1](../p2-macro/01-gdp-growth-cycles.md) | Real GDP / PMI / IIP second-derivative tracker |
| 3 | Inflation regimes, central-bank reaction functions & real rates | [2.2](../p2-macro/02-inflation-central-banks.md) | RBI/Fed policy-rate & CPI/WPI transmission map |
| 4 | Sovereign curves, term spreads, real yields & credit spreads | [2.3](../p2-macro/03-bonds-yields-duration-convexity.md) | Yield-curve regime & duration risk dashboard |
| 5 | Four-Quadrant Macro Regimes & cross-asset intermarket shifts | [2.4](../p2-macro/04-cross-asset-regimes.md) | Quad 1–4 sector & asset allocation playbook |
| 6 | Top-down macro-to-micro funnel, catalysts & variant perception | [6.2](../p6-itpm-long-short/02-macro-to-micro-idea-generation.md) | Consensus-vs-Variant thesis sheet with catalysts |
| 7 | Forensic accounting & short-idea earnings-quality screening | [3.1](../p3-fundamentals/01-financial-statements.md), [3.2](../p3-fundamentals/02-ratios-dupont-quality.md) | Accrual, working-capital & DuPont red-flag screen |
| 8 | Intrinsic valuation asymmetry (Bull/Base/Bear skew) | [3.3](../p3-fundamentals/03-tvm-wacc-capm.md), [3.4](../p3-fundamentals/04-valuation-modeling.md) | Risk-reward skew table (`>= 3:1` asymmetric setup) |
| 9 | Gross exposure, net exposure, dollar-neutral & beta-neutral books | [6.3](../p6-itpm-long-short/03-long-short-book-mechanics.md) | Live book exposure & beta-hedge ledger |
| 10 | Short-selling mechanics, SLBM borrow costs, squeezes & futures shorts | [1.6](../p1-foundations/06-derivatives-shorting-overview.md), [6.3](../p6-itpm-long-short/03-long-short-book-mechanics.md), [7.1](../p7-derivatives-governance/01-forwards-futures.md) | Short-carry & squeeze-risk stress audit |
| 11 | Pairs trading, sector relative value & cointegrated spreads | [5.2](../p5-quant/02-correlation-regression-timeseries.md), [6.4](../p6-itpm-long-short/04-pairs-relative-value.md) | Hedge-ratio & z-score spread entry/exit engine |
| 12 | Volatility-adjusted sizing & correlation / factor-crowding limits | [5.5](../p5-quant/05-quant-risk-portfolio-math.md), [6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md) | Equal-vol risk-unit position sizer in `Decimal` |
| 13 | Portfolio hedging via index futures & options overlays | [7.1](../p7-derivatives-governance/01-forwards-futures.md), [7.2](../p7-derivatives-governance/02-options-pricing-strategies.md), [7.3](../p7-derivatives-governance/03-hedging-research-reports.md) | Beta-hedge & tail-hedge collar specification |
| 14 | Trade journaling, behavioral discipline & Alpha/Beta attribution | [4.4](../p4-technical/04-elliott-psychology-terminal.md), [6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md), [8.1](01-capstone-tracks.md) | Exact Long Alpha + Short Alpha + Beta P&L split |

---

## 2. Quantitative Analysis & Systematic Trading Matrix

| # | Quantitative Competency | Exact Book Chapter(s) | Core Mastery Deliverable |
| :-: | :--- | :--- | :--- |
| 1 | Exact `Decimal` arithmetic, compounding, CAGR & log returns | [1.1](../p1-foundations/01-math-compounding.md) | Zero-float return & compounding engine |
| 2 | Order-book microstructure, slippage, impact & settlement mechanics | [1.2](../p1-foundations/02-markets-microstructure.md) | Realistic execution-cost & tick-impact model |
| 3 | Probability spaces, moments, skewness, kurtosis & fat tails | [5.1](../p5-quant/01-probability-distributions-tails.md) | Tail-risk departure from Gaussian benchmark |
| 4 | Covariance matrices, correlation stability & spurious correlation | [5.2](../p5-quant/02-correlation-regression-timeseries.md) | Rolling correlation & regime-break detector |
| 5 | OLS regression, ANOVA, residual diagnostics & factor betas | [5.2](../p5-quant/02-correlation-regression-timeseries.md) | Multi-variable factor regression with t-stats |
| 6 | Stationarity (ADF), cointegration (Engle-Granger) & mean reversion | [5.2](../p5-quant/02-correlation-regression-timeseries.md), [6.4](../p6-itpm-long-short/04-pairs-relative-value.md) | Stat-arb spread stationarity & half-life audit |
| 7 | Factor investing (Value, Momentum, Quality, Size, Low-Vol) | [5.3](../p5-quant/03-factors-alpha-research.md) | Cross-sectional factor construction pipeline |
| 8 | Fama-MacBeth regressions, IC, IR & Fundamental Law (`IR = IC * sqrt(BR)`) | [5.3](../p5-quant/03-factors-alpha-research.md) | Information Coefficient & breadth decomposition |
| 9 | Backtesting biases (look-ahead, survivorship, selection, snooping) | [5.4](../p5-quant/04-backtesting-overfitting-dsr.md) | Bias-audit checklist for point-in-time datasets |
| 10 | Walk-forward validation, Monte Carlo & Deflated Sharpe Ratio (DSR) | [5.4](../p5-quant/04-backtesting-overfitting-dsr.md) | Out-of-sample DSR & permutation p-value report |
| 11 | Markowitz mean-variance frontier, CAL, CML & SML | [3.3](../p3-fundamentals/03-tvm-wacc-capm.md), [5.5](../p5-quant/05-quant-risk-portfolio-math.md) | Efficient frontier & Sharpe-optimal tangency build |
| 12 | Value-at-Risk (VaR), Conditional VaR (CVaR / Expected Shortfall) | [5.5](../p5-quant/05-quant-risk-portfolio-math.md) | 95%/99% Historical & Parametric tail-loss engine |
| 13 | Fractional Kelly Criterion & Risk Parity allocation | [5.5](../p5-quant/05-quant-risk-portfolio-math.md), [6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md) | Volatility-targeted & Kelly-capped sizing module |
| 14 | Derivatives pricing (Cost of Carry, Put-Call Parity, Black-Scholes, Greeks) | [7.1](../p7-derivatives-governance/01-forwards-futures.md), [7.2](../p7-derivatives-governance/02-options-pricing-strategies.md) | Exact option-payoff & Greek-hedging calculator |

---

## 3. NIFM Research Analyst Syllabus (All 39 Chapters Mapped)

Every chapter (`Ch. 01` through `Ch. 39`) of the standard NIFM Research Analyst curriculum maps cleanly into Parts I–III and VII:

| NIFM Ch. | Syllabus Module & Topic Coverage | Exact Book Chapter(s) |
| :---: | :--- | :--- |
| **01–03** | Introduction to Research Analyst Profession, Indian Securities Markets & Market Participants | [1.2](../p1-foundations/02-markets-microstructure.md), [7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md) |
| **04–06** | Primary & Secondary Markets, Order Books, Clearing, Settlement & Market Indices | [1.2](../p1-foundations/02-markets-microstructure.md), [1.3](../p1-foundations/03-equities-corporate-actions.md) |
| **07–09** | Equity Shares, Ownership Rights, Bonus/Splits/Rights/Buybacks & Corporate Actions | [1.3](../p1-foundations/03-equities-corporate-actions.md) |
| **10–12** | Fixed Income Securities: T-Bills, G-Secs, Corporate Bonds, Debentures & Hybrids | [1.4](../p1-foundations/04-fixed-income-instruments.md) |
| **13–15** | Mutual Funds, NAV, ETFs, REITs/InvITs, AIFs & Derivatives Overview | [1.5](../p1-foundations/05-funds-alternatives.md), [1.6](../p1-foundations/06-derivatives-shorting-overview.md) |
| **16–18** | Microeconomics, Industry Structure (Porter's 5 Forces), Moats & Cyclicality | [2.1](../p2-macro/01-gdp-growth-cycles.md), [3.2](../p3-fundamentals/02-ratios-dupont-quality.md), [6.2](../p6-itpm-long-short/02-macro-to-micro-idea-generation.md) |
| **19–21** | Macroeconomics: GDP, IIP, PMI, Inflation (CPI/WPI), Monetary & Fiscal Policy | [2.1](../p2-macro/01-gdp-growth-cycles.md), [2.2](../p2-macro/02-inflation-central-banks.md) |
| **22–23** | Bond Pricing, YTM, Duration, Convexity, Yield Curves & Cross-Asset Intermarket Flows | [2.3](../p2-macro/03-bonds-yields-duration-convexity.md), [2.4](../p2-macro/04-cross-asset-regimes.md) |
| **24–26** | Reading Annual Reports, Balance Sheet, Income Statement, Cash Flows & Forensic Flags | [3.1](../p3-fundamentals/01-financial-statements.md) |
| **27–29** | Financial Ratios, Step-Wise DuPont Analysis, ROIC, Working Capital & Earnings Quality | [3.2](../p3-fundamentals/02-ratios-dupont-quality.md) |
| **30–31** | Time Value of Money, NPV/IRR, CAPM, Beta & Weighted Average Cost of Capital (WACC) | [1.1](../p1-foundations/01-math-compounding.md), [3.3](../p3-fundamentals/03-tvm-wacc-capm.md) |
| **32–34** | Valuation Models: DDM, FCFF/FCFE DCF, Relative Multiples (P/E, EV/EBITDA), SOTP & 3-Statement Modeling | [3.4](../p3-fundamentals/04-valuation-modeling.md) |
| **35–36** | Risk-Return Math, Technical Context for Entry/Exit, Futures/Options & Portfolio Hedging | [4.1](../p4-technical/01-dow-trends-candlesticks.md), [5.5](../p5-quant/05-quant-risk-portfolio-math.md), [7.1](../p7-derivatives-governance/01-forwards-futures.md)–[7.3](../p7-derivatives-governance/03-hedging-research-reports.md) |
| **37** | Institutional Research Report Structure, Buy/Hold/Sell Ratings & Communication | [7.3](../p7-derivatives-governance/03-hedging-research-reports.md) |
| **38–39** | SEBI (RA) Regulations 2014, PIT/PFUTP Insider Trading Rules, Disclosures & Professional Ethics | [7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md) |

---

## 4. IFMC NISM Series XV Prep Syllabus (All 70 Topics Mapped)

All 70 granular topics (`T01`–`T70`) tested in IFMC-style NISM Series XV preparation map to exact chapters and sprint drills:

| Topic IDs | Syllabus Cluster (70 Topics Total) | Exact Book Chapter(s) |
| :---: | :--- | :--- |
| **T01–T06** | Role of Research Analyst, Buy-Side vs. Sell-Side, Research Ethics & Information Sources | [1.2](../p1-foundations/02-markets-microstructure.md), [7.3](../p7-derivatives-governance/03-hedging-research-reports.md), [7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md) |
| **T07–T14** | Indian Capital Market Architecture, Exchanges, Depositories, Clearing, T+1 Settlement & Indices | [1.2](../p1-foundations/02-markets-microstructure.md), [1.3](../p1-foundations/03-equities-corporate-actions.md) |
| **T15–T22** | Asset Classes: Equities, Corporate Actions, Bonds, Money-Market, Mutual Funds, ETFs, REITs & Derivatives | [1.3](../p1-foundations/03-equities-corporate-actions.md)–[1.6](../p1-foundations/06-derivatives-shorting-overview.md) |
| **T23–T30** | Macro Analysis: GDP, Output Gap, CPI/WPI, RBI MPC, Fiscal Deficit, FX & Global Macro Linkages | [2.1](../p2-macro/01-gdp-growth-cycles.md), [2.2](../p2-macro/02-inflation-central-banks.md), [2.4](../p2-macro/04-cross-asset-regimes.md) |
| **T31–T36** | Fixed-Income Mechanics: Yield Curves, YTM, Macaulay/Modified Duration, Convexity & Credit Ratings | [1.4](../p1-foundations/04-fixed-income-instruments.md), [2.3](../p2-macro/03-bonds-yields-duration-convexity.md) |
| **T37–T44** | Company & Industry Analysis: Qualitative Moats, Management Governance, PESTLE, Porter & Annual Reports | [3.1](../p3-fundamentals/01-financial-statements.md), [6.2](../p6-itpm-long-short/02-macro-to-micro-idea-generation.md) |
| **T45–T52** | Financial Statement Analysis: P&L, Balance Sheet, Cash Flow, Ratios, DuPont, ROIC & Forensic Red Flags | [3.1](../p3-fundamentals/01-financial-statements.md), [3.2](../p3-fundamentals/02-ratios-dupont-quality.md) |
| **T53–T60** | Valuation Principles: TVM, Compounding, CAPM, WACC, DDM, DCF, Multiples, EV/EBITDA & SOTP | [1.1](../p1-foundations/01-math-compounding.md), [3.3](../p3-fundamentals/03-tvm-wacc-capm.md), [3.4](../p3-fundamentals/04-valuation-modeling.md) |
| **T61–T65** | Risk-Return Metrics, Behavioral Biases, Technical Overlay, Hedging & Research Report Checklist | [4.4](../p4-technical/04-elliott-psychology-terminal.md), [5.1](../p5-quant/01-probability-distributions-tails.md), [5.5](../p5-quant/05-quant-risk-portfolio-math.md), [7.3](../p7-derivatives-governance/03-hedging-research-reports.md) |
| **T66–T70** | SEBI RA/IA/PIT/PFUTP/LODR Regulations, Disclosure Tables, Record-Keeping & Timed Mock Sprints | [7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md), [8.2](02-certification-sprints.md) |

---

## 5. NISM PGP (PM + IA + RA) & IFTA CFTe I/II / CMT Matrix

| Domain / Track | Key Modules & Exam Blueprints | Exact Book Chapter(s) |
| :--- | :--- | :--- |
| **NISM PGP — Portfolio Management (PM)** | Asset allocation, IPS, Markowitz/CAPM, performance attribution, PMS regulations, derivatives hedging, behavioral finance | [1.1](../p1-foundations/01-math-compounding.md), [2.3](../p2-macro/03-bonds-yields-duration-convexity.md), [2.4](../p2-macro/04-cross-asset-regimes.md), [3.3](../p3-fundamentals/03-tvm-wacc-capm.md), [5.5](../p5-quant/05-quant-risk-portfolio-math.md), [6.3](../p6-itpm-long-short/03-long-short-book-mechanics.md), [6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md), [7.3](../p7-derivatives-governance/03-hedging-research-reports.md), [7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md) |
| **NISM PGP — Investment Advisory (IA)** | Household cash-flow & goal planning, fixed-income/MF/REIT selection, real after-tax returns, risk profiling, SEBI IA fiduciary rules | [1.1](../p1-foundations/01-math-compounding.md), [1.4](../p1-foundations/04-fixed-income-instruments.md), [1.5](../p1-foundations/05-funds-alternatives.md), [2.2](../p2-macro/02-inflation-central-banks.md), [2.3](../p2-macro/03-bonds-yields-duration-convexity.md), [3.3](../p3-fundamentals/03-tvm-wacc-capm.md), [5.5](../p5-quant/05-quant-risk-portfolio-math.md), [7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md), [8.1](01-capstone-tracks.md) |
| **NISM PGP — Research Analysis (RA)** | Financial reporting, forensic quality, macroeconomic transmission, DCF/relative valuation, initiation report writing, SEBI RA code | [1.2](../p1-foundations/02-markets-microstructure.md), [1.3](../p1-foundations/03-equities-corporate-actions.md), [2.1](../p2-macro/01-gdp-growth-cycles.md)–[2.4](../p2-macro/04-cross-asset-regimes.md), [3.1](../p3-fundamentals/01-financial-statements.md)–[3.4](../p3-fundamentals/04-valuation-modeling.md), [7.3](../p7-derivatives-governance/03-hedging-research-reports.md), [7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md), [8.1](01-capstone-tracks.md) |
| **IFTA CFTe Level I** | Dow Theory, chart construction, trendlines, S/R, candlesticks, classical chart patterns, gaps, volume, breadth, indicators, Elliott Wave, intermarket analysis, ethics | [2.4](../p2-macro/04-cross-asset-regimes.md), [4.1](../p4-technical/01-dow-trends-candlesticks.md), [4.2](../p4-technical/02-patterns-gaps-volume-cycles.md), [4.3](../p4-technical/03-indicators-math.md), [4.4](../p4-technical/04-elliott-psychology-terminal.md), [7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md), [8.2](02-certification-sprints.md) |
| **IFTA CFTe Level II** | Multi-timeframe constructed chart synthesis, macro/intermarket context, indicator divergence, risk/stop placement, trade management & alternative scenarios | [2.4](../p2-macro/04-cross-asset-regimes.md), [4.1](../p4-technical/01-dow-trends-candlesticks.md)–[4.4](../p4-technical/04-elliott-psychology-terminal.md), [5.4](../p5-quant/04-backtesting-overfitting-dsr.md), [6.1](../p6-itpm-long-short/01-retail-vs-institutional-mindset.md), [8.1](01-capstone-tracks.md), [8.2](02-certification-sprints.md) |
| **CMT Level I** | Technical foundations, chart & pattern analysis, volatility & statistical distributions, correlation, system design, behavioral biases & CMT ethics | [4.1](../p4-technical/01-dow-trends-candlesticks.md)–[4.4](../p4-technical/04-elliott-psychology-terminal.md), [5.1](../p5-quant/01-probability-distributions-tails.md), [5.2](../p5-quant/02-correlation-regression-timeseries.md), [5.4](../p5-quant/04-backtesting-overfitting-dsr.md), [5.5](../p5-quant/05-quant-risk-portfolio-math.md), [7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md), [8.2](02-certification-sprints.md) |

---

## 6. How to Audit Your Personal Coverage

Before booking any exam slot or capstone defense:
1. Run through the relevant table above and mark each chapter **Green** (can derive from blank page + build in `Decimal`), **Amber** (recognize concepts but miss edge cases), or **Red** (cannot reproduce without notes).
2. Convert every **Red** and **Amber** cell to **Green** using the [Feynman Blank-Page Protocol](../front/feynman-method.md) and the [4-Week Mock Sprint](02-certification-sprints.md).
3. Verify you have at least one reproducible script or written artifact tied to every major pillar in your chosen [Capstone Track](01-capstone-tracks.md).

---

**Next:** [8.4 — Curated Reading & Resource List](04-reading-list.md)
