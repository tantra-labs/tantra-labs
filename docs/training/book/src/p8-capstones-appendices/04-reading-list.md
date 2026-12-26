# 8.4 — Curated Reading & Resource List

> *"Never confuse memorizing the name of a bird with knowing something about the bird."* — Richard P. Feynman

Reading finance books passively from cover to cover produces comfortable illiteracy. Treat every book below as a **mental-model workbench**: read one chapter, close the cover, reconstruct the core mechanism in your Feynman Notebook ([Feynman Method](../front/feynman-method.md)), and test it immediately against live Indian or global market data in your [Tantra Environment](../front/tantra-environment.md).

Every reference below is linked to the exact chapters of this course that it deepens, together with the single sharpest mental model to extract.

---

## 1. Feynman Learning & First-Principles Thinking

| Author & Title | Deepens Chapters | Feynman Mental Model to Extract |
| :--- | :--- | :--- |
| **Richard P. Feynman** — *Surely You're Joking, Mr. Feynman!* & *The Pleasure of Finding Things Out* | [Feynman Method](../front/feynman-method.md), [8.1](01-capstone-tracks.md) | Intellectual honesty means testing every claim until it breaks—especially your own favorite hypothesis. |
| **Daniel Kahneman** — *Thinking, Fast and Slow* | [4.4](../p4-technical/04-elliott-psychology-terminal.md), [6.1](../p6-itpm-long-short/01-retail-vs-institutional-mindset.md) | System 1 narratives feel effortlessly true during market stress; only pre-committed System 2 rules protect capital. |
| **Nassim Nicholas Taleb** — *Fooled by Randomness* & *The Black Swan* | [5.1](../p5-quant/01-probability-distributions-tails.md), [5.4](../p5-quant/04-backtesting-overfitting-dsr.md), [5.5](../p5-quant/05-quant-risk-portfolio-math.md) | Financial returns live in Extremistan—never confuse a lucky short-term equity curve with positive true expectancy. |
| **Philip Tetlock & Dan Gardner** — *Superforecasting* | [6.2](../p6-itpm-long-short/02-macro-to-micro-idea-generation.md), [6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md) | Think in calibrated probabilities, anchor on base rates first, and update cleanly when disconfirming evidence arrives. |

---

## 2. Macroeconomics, GDP & Fixed Income / Bonds

| Author & Title | Deepens Chapters | Feynman Mental Model to Extract |
| :--- | :--- | :--- |
| **Frank J. Fabozzi** — *Bond Markets, Analysis, and Strategies* | [1.4](../p1-foundations/04-fixed-income-instruments.md), [2.3](../p2-macro/03-bonds-yields-duration-convexity.md) | Every bond is simply a deterministic schedule of cash flows discounted across a term structure; duration and convexity govern its price curvature. |
| **Bruce Tuckman & Angel Serrat** — *Fixed Income Securities* | [2.3](../p2-macro/03-bonds-yields-duration-convexity.md), [7.1](../p7-derivatives-governance/01-forwards-futures.md) | Spot rates, forward rates, and par yields are exact no-arbitrage transformations of one another—never mix them loosely. |
| **Ray Dalio** — *Principles for Navigating Big Debt Crises* & *How the Economic Machine Works* | [2.1](../p2-macro/01-gdp-growth-cycles.md), [2.2](../p2-macro/02-inflation-central-banks.md), [2.4](../p2-macro/04-cross-asset-regimes.md) | Credit creation drives short- and long-term debt cycles; watch whether central banks monetize debt into inflationary or deflationary deleveragings. |
| **Bernard Baumohl** — *The Secrets of Economic Indicators* | [2.1](../p2-macro/01-gdp-growth-cycles.md), [2.2](../p2-macro/02-inflation-central-banks.md) | Markets reprice the *surprise* and *rate of change* in leading indicators (PMI, payrolls, CPI), not the stale headline level. |
| **RBI Monetary Policy Reports & MoSPI GDP/CPI Releases** *(Primary Sources)* | [2.1](../p2-macro/01-gdp-growth-cycles.md), [2.2](../p2-macro/02-inflation-central-banks.md), [2.4](../p2-macro/04-cross-asset-regimes.md) | Read the primary liquidity, inflation-projection, and output-gap tables directly before reading any brokerage commentary. |

---

## 3. Fundamental Analysis & Valuation

| Author & Title | Deepens Chapters | Feynman Mental Model to Extract |
| :--- | :--- | :--- |
| **Aswath Damodaran** — *Investment Valuation* & *Narrative and Numbers* | [3.3](../p3-fundamentals/03-tvm-wacc-capm.md), [3.4](../p3-fundamentals/04-valuation-modeling.md) | Every valuation marries a believable business narrative to disciplined cash-flow, reinvestment, and risk inputs—neither works alone. |
| **Stephen Penman** — *Financial Statement Analysis and Security Valuation* | [3.1](../p3-fundamentals/01-financial-statements.md), [3.2](../p3-fundamentals/02-ratios-dupont-quality.md) | Separate operating assets from financing activities so leverage never masquerades as true operational profitability. |
| **Simon Benninga** — *Financial Modeling* | [3.3](../p3-fundamentals/03-tvm-wacc-capm.md), [3.4](../p3-fundamentals/04-valuation-modeling.md) | A real 3-statement model is a closed accounting loop where Cash and Balance Sheet reconcile automatically without manual plugs. |
| **Benjamin Graham** — *The Intelligent Investor* *(especially Ch. 8 & Ch. 20)* | [1.3](../p1-foundations/03-equities-corporate-actions.md), [3.4](../p3-fundamentals/04-valuation-modeling.md), [6.1](../p6-itpm-long-short/01-retail-vs-institutional-mindset.md) | Mr. Market is your counterparty, not your advisor; Margin of Safety is how you survive estimation error. |
| **Bruce Greenwald** — *Value Investing* & *Competition Demystified* | [3.2](../p3-fundamentals/02-ratios-dupont-quality.md), [3.4](../p3-fundamentals/04-valuation-modeling.md), [6.2](../p6-itpm-long-short/02-macro-to-micro-idea-generation.md) | Growth creates value *only* inside a durable barrier to entry where ROIC exceeds WACC; outside a moat, growth destroys capital. |
| **William Thorndike** — *The Outsiders* | [1.3](../p1-foundations/03-equities-corporate-actions.md), [3.2](../p3-fundamentals/02-ratios-dupont-quality.md) | Long-run per-share compounding is governed as much by disciplined capital allocation (buybacks, M&A, capex) as by operating margins. |

---

## 4. Technical Analysis & CFTe / CMT Core

| Author & Title | Deepens Chapters | Feynman Mental Model to Extract |
| :--- | :--- | :--- |
| **Robert Edwards & John Magee** — *Technical Analysis of Stock Trends* | [4.1](../p4-technical/01-dow-trends-candlesticks.md), [4.2](../p4-technical/02-patterns-gaps-volume-cycles.md) | Classical chart patterns are visual records of supply-demand absorption and institutional accumulation or distribution. |
| **John J. Murphy** — *Technical Analysis of the Financial Markets* & *Intermarket Analysis* | [2.4](../p2-macro/04-cross-asset-regimes.md), [4.1](../p4-technical/01-dow-trends-candlesticks.md)–[4.3](../p4-technical/03-indicators-math.md) | Equities, bonds, currencies, and commodities never trade in isolation; intermarket divergences warn before equity trends break. |
| **Martin J. Pring** — *Technical Analysis Explained* | [4.2](../p4-technical/02-patterns-gaps-volume-cycles.md), [4.3](../p4-technical/03-indicators-math.md) | Align primary, intermediate, and short-term momentum cycles so you never fight a secular trend for a minor bounce. |
| **Steve Nison** — *Japanese Candlestick Charting Techniques* | [4.1](../p4-technical/01-dow-trends-candlesticks.md) | A single candle means nothing in isolation; candlestick signals only carry edge at major structural support, resistance, or trend extremes. |
| **Constance Brown** — *Technical Analysis for the Trading Professional* | [4.3](../p4-technical/03-indicators-math.md), [4.4](../p4-technical/04-elliott-psychology-terminal.md) | Oscillators like RSI shift their equilibrium ranges between bull and bear markets—never treat 70/30 as static mechanical triggers. |
| **A. J. Frost & Robert Prechter** — *Elliott Wave Principle* | [4.4](../p4-technical/04-elliott-psychology-terminal.md) | Use wave counts as probabilistic maps with strict invalidation levels, never as dogmatic predictions. |
| **Alexander Elder** — *Trading for a Living* | [4.4](../p4-technical/04-elliott-psychology-terminal.md), [6.1](../p6-itpm-long-short/01-retail-vs-institutional-mindset.md) | Survival rests on three legs—Mind, Method, and Money—and the 2% trade / 6% monthly drawdown cap keeps you in the game. |
| **Charles Kirkpatrick & Julie Dahlquist** — *Technical Analysis: The Complete Resource* | [4.1](../p4-technical/01-dow-trends-candlesticks.md)–[4.4](../p4-technical/04-elliott-psychology-terminal.md), [5.4](../p5-quant/04-backtesting-overfitting-dsr.md) | Bridge classical chart reading with statistical testing so every technical hypothesis is falsifiable. |

---

## 5. Quantitative Finance & Systematic Trading

| Author & Title | Deepens Chapters | Feynman Mental Model to Extract |
| :--- | :--- | :--- |
| **Richard Grinold & Ronald Kahn** — *Active Portfolio Management* | [5.3](../p5-quant/03-factors-alpha-research.md), [6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md) | Information Ratio equals skill times the square root of independent breadth (`IR = IC * sqrt(BR)`)—small real edge scaled cleanly beats fragile concentrated bets. |
| **Marcos López de Prado** — *Advances in Financial Machine Learning* | [5.4](../p5-quant/04-backtesting-overfitting-dsr.md) | Most published backtests are false discoveries; use purged walk-forward validation and Deflated Sharpe Ratio to separate signal from search noise. |
| **Ernest P. Chan** — *Quantitative Trading* & *Algorithmic Trading* | [5.2](../p5-quant/02-correlation-regression-timeseries.md), [6.4](../p6-itpm-long-short/04-pairs-relative-value.md) | Mean reversion requires cointegration, not merely high correlation, and realistic slippage kills thin-margin ideas. |
| **Robert Carver** — *Systematic Trading* | [5.5](../p5-quant/05-quant-risk-portfolio-math.md), [6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md) | Volatility-targeted position sizing and instrument diversification drive far more real-world Sharpe than complex entry rules. |
| **Stefan Jansen** — *Machine Learning for Algorithmic Trading* | [5.3](../p5-quant/03-factors-alpha-research.md), [5.4](../p5-quant/04-backtesting-overfitting-dsr.md) | Clean point-in-time feature engineering and strict leakage prevention matter infinitely more than fancy model architectures. |
| **Edwin Elton, Martin Gruber et al.** — *Modern Portfolio Theory and Investment Analysis* | [3.3](../p3-fundamentals/03-tvm-wacc-capm.md), [5.5](../p5-quant/05-quant-risk-portfolio-math.md) | Diversification reduces variance through off-diagonal covariance terms—understand the exact algebra behind CAL, CML, and SML. |

---

## 6. Institutional Long-Short & ITPM Mindset

| Author & Title | Deepens Chapters | Feynman Mental Model to Extract |
| :--- | :--- | :--- |
| **Jack D. Schwager** — *Market Wizards* & *Hedge Fund Market Wizards* | [6.1](../p6-itpm-long-short/01-retail-vs-institutional-mindset.md), [6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md) | Every elite trader has a different edge, but every single one shares obsessive risk control and rapid admission of mistakes. |
| **Joel Greenblatt** — *You Can Be a Stock Market Genius* | [1.3](../p1-foundations/03-equities-corporate-actions.md), [6.2](../p6-itpm-long-short/02-macro-to-micro-idea-generation.md) | Institutional forced selling around spin-offs, restructurings, and corporate actions creates repeatable non-consensus mispricings. |
| **Michael Steinhardt** — *No Bull* | [6.2](../p6-itpm-long-short/02-macro-to-micro-idea-generation.md), [6.3](../p6-itpm-long-short/03-long-short-book-mechanics.md) | Variant perception only pays when you are both *different from consensus* and *right* before the catalyst hits. |
| **Edward O. Thorp** — *A Man for All Markets* | [5.5](../p5-quant/05-quant-risk-portfolio-math.md), [7.2](../p7-derivatives-governance/02-options-pricing-strategies.md) | Edge plus disciplined Kelly sizing compounds wealth across decades; over-betting even a winning edge guarantees ruin. |
| **Institutional PM Letters** *(Buffett, Howard Marks / Oaktree, Greenlight, Baupost)* | [3.4](../p3-fundamentals/04-valuation-modeling.md), [6.1](../p6-itpm-long-short/01-retail-vs-institutional-mindset.md)–[6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md) | Study how professional capital allocators reason through cycle extremes, liquidity traps, and drawdowns in real time. |

---

## 7. Indian Regulations, Primary Filings & Companion Reading List

Always verify statutory rules directly against primary Indian regulatory texts rather than third-party blogs ([7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md)):

- **SEBI Statutory Regulations:**
  - *SEBI (Research Analysts) Regulations, 2014* (and latest amendments on RA qualification, deposits, and disclosures)
  - *SEBI (Investment Advisers) Regulations, 2013* (fiduciary segregation, client agreement, fee caps)
  - *SEBI (Portfolio Managers) Regulations, 2020* (minimum ticket size, benchmark reporting, fee structures)
  - *SEBI (Prohibition of Insider Trading) Regulations, 2015* & *SEBI (PFUTP) Regulations, 2003*
- **Official NISM Workbooks:** *NISM Series VIII (Equity Derivatives)*, *NISM Series XV (Research Analyst)*, *NISM Series V-A (Mutual Fund Distributors)*, *NISM Series X-A & X-B (Investment Adviser)*, and *NISM Series IX (Merchant Banking)*.
- **Primary Indian Market Data & Filings:** NSE/BSE corporate filings, DRHPs/RHPs, Annual Reports (MD&A, Auditor's Report, Related-Party Notes), CCIL sovereign yield curves, AMFI scheme disclosures, and RBI Database on Indian Economy (DBIE).
- **Workspace Companion Reading Library:** For extended reading notes, paper summaries, and engineering references maintained alongside this curriculum, consult `docs/reading-list/` in the repository.

---

## 8. Suggested 12-Month Post-Course Reading Cadence by Track

Do not try to read all 30 titles at once. Pick **4 deep books per year** (one per quarter) aligned to your [Capstone Track](01-capstone-tracks.md):

- **Track LS-PM:** Dalio -> Greenwald -> Steinhardt -> Carver
- **Track QUANT:** Grinold & Kahn -> López de Prado -> Chan -> Carver
- **Track RA:** Penman -> Damodaran -> Benninga -> Greenwald
- **Track TA:** Murphy -> Pring -> Constance Brown -> Kirkpatrick & Dahlquist
- **Track IA:** Fabozzi -> Graham -> Kahneman -> SEBI IA Regulations & RBI Reports

---

**Next:** [8.5 — Career Pathways & Interview-Ready Portfolio Deliverables](05-career-pathways.md)
