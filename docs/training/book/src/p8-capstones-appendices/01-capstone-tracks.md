# 8.1 — Specialization Capstones (Long-Short PM, Quant, RA, TA & IA)

> *"What I cannot create, I do not understand."* — Richard P. Feynman

Completing thirty chapters of capital markets theory without building a live, auditable body of work is like memorizing a flight manual without touching the yoke. Real markets do not issue multiple-choice questions; they issue margin calls, regime shifts, earnings restatements, and liquidity droughts.

Every learner in this program finishes by choosing **at least one** of five institutional specialization capstones. In keeping with the [Feynman Learning Method](../front/feynman-method.md), you do not pass a capstone merely by uploading a spreadsheet or PDF. You graduate by **defending your work live**—explaining every mechanism from first principles on a blank whiteboard, demonstrating exact `Decimal` arithmetic, and pointing out the exact conditions under which your own thesis or model fails.

---

## 1. The Feynman Defense Model

Every capstone consists of three inseparable artifacts:

1. **The Working Engine** — A live paper portfolio, reproducible `Decimal` research pipeline, linked 3-statement valuation model, constructed multi-timeframe chart book, or client Investment Policy Statement (IPS).
2. **The Institutional Memorandum** — A concise, publication-grade written document with explicit thesis, counter-thesis, risk triggers, data lineage, and regulatory disclosures.
3. **The 30-Minute Live Feynman Defense** — A structured adversarial panel where you teach your thesis in 10 minutes without jargon, then answer 20 minutes of "five-whys" interrogation on assumptions, edge cases, and failure modes.

If you cannot explain why a single cell in your valuation model moves, why your factor Sharpe collapsed out-of-sample, or why your short leg had positive beta during a rally, the defense pauses until you can rebuild that piece from scratch.

---

## 2. The Five Specialization Tracks

### Track LS-PM — Long-Short Portfolio Management (ITPM Track)

**Target Role:** Buy-side analyst, long-short PM trainee, prop-desk portfolio strategist.

**Core Objective:** Run a disciplined **12-week live paper long-short equity book** anchored in top-down macro regimes and bottom-up variant perception.

**Mandatory Deliverables:**
- **4-Quadrant Macro Regime Memo:** Current rate-of-change (RoC) assessment of real growth and inflation ([2.1](../p2-macro/01-gdp-growth-cycles.md), [2.2](../p2-macro/02-inflation-central-banks.md), [2.4](../p2-macro/04-cross-asset-regimes.md)) with explicit sector tilt implications and yield-curve read ([2.3](../p2-macro/03-bonds-yields-duration-convexity.md)).
- **6 to 10 Time-Stamped Trade Ideas:** Balanced across long and short books, each sourced through the top-down funnel ([6.2](../p6-itpm-long-short/02-macro-to-micro-idea-generation.md)) with an explicit consensus-vs-variant table, dated catalysts, and pre-defined thesis-invalidation triggers.
- **Exposure & Risk Ledger:** Weekly gross exposure, net exposure, portfolio beta, sector net exposure, and SLBM / futures shorting carry costs ([1.6](../p1-foundations/06-derivatives-shorting-overview.md), [6.3](../p6-itpm-long-short/03-long-short-book-mechanics.md)). Maintain dynamic net exposure aligned to the macro quadrant (or strict beta-neutrality within `±0.10` beta if running market-neutral).
- **Volatility-Adjusted Sizing & Correlation Audit:** Equal-risk-unit sizing derived from realized volatility and pairwise correlation checks ([6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md))—zero gut-feel sizing.
- **Full Performance & Attribution Report:** Exact `Decimal` decomposition of total P&L into **Long Alpha**, **Short Alpha**, **Market Beta Contribution**, and **Financing/Transaction Drag** ([6.1](../p6-itpm-long-short/01-retail-vs-institutional-mindset.md), [6.5](../p6-itpm-long-short/05-portfolio-construction-attribution.md)), plus a candid trade-journal post-mortem of your two worst decisions.

---

### Track QUANT — Quantitative Research & Systematic Alpha

**Target Role:** Junior quant researcher, systematic strategist, backtest & risk engineer.

**Core Objective:** Design, validate, and stress-test a reproducible systematic strategy (cross-sectional multi-factor equity model or cointegrated pairs/sector relative-value engine) that survives institutional overfitting audits.

**Mandatory Deliverables:**
- **Exact-Arithmetic Codebase:** Strategy, portfolio constructor, and cost simulator implemented strictly in `decimal.Decimal` ([1.1](../p1-foundations/01-math-compounding.md), [Tantra Environment](../front/tantra-environment.md))—zero floating-point currency or quantity drift.
- **Statistical Edge Proof:**
  - *If Multi-Factor:* Fama-MacBeth cross-sectional regressions, time-series Information Coefficient (IC), Information Ratio (IR), turnover decay, and Fundamental Law decomposition ([5.3](../p5-quant/03-factors-alpha-research.md)).
  - *If Pairs / Relative Value:* Augmented Dickey-Fuller (ADF) stationarity, Engle-Granger / Johansen cointegration, hedge-ratio stability, and half-life of mean reversion ([5.2](../p5-quant/02-correlation-regression-timeseries.md), [6.4](../p6-itpm-long-short/04-pairs-relative-value.md)).
- **Anti-Overfitting Audit:** Explicit defense against look-ahead bias, survivorship bias, and data snooping; anchored or rolling **walk-forward validation**; **Monte Carlo** return-order and noise-injection tests; and **Deflated Sharpe Ratio (DSR)** accounting for the exact number of trials run ([5.4](../p5-quant/04-backtesting-overfitting-dsr.md)).
- **Transaction-Cost & Tail-Risk Stress Test:** Sensitivity matrix across 1x, 2x, and 3x realistic Indian execution costs (brokerage, STT, exchange fees, stamp duty, market-impact slippage), plus historical/parametric 95%/99% VaR, CVaR, and fractional Kelly or Risk Parity sizing ([5.1](../p5-quant/01-probability-distributions-tails.md), [5.5](../p5-quant/05-quant-risk-portfolio-math.md)).

---

### Track RA — Equity Research Analyst

**Target Role:** Sell-side or buy-side equity research analyst, fundamental credit/equity associate.

**Core Objective:** Produce an institutional-grade initiation-of-coverage package on a listed Indian (NSE/BSE) or global company that could be handed directly to an investment committee.

**Mandatory Deliverables:**
- **Audited 3-Statement Financial Model:** 5 years of clean historical filings (Income Statement, Balance Sheet, Cash Flow Statement) + 5 years of driver-based projections reconciling Cash, Retained Earnings, Working Capital, Debt, and PP&E to the exact rupee ([3.1](../p3-fundamentals/01-financial-statements.md), [3.4](../p3-fundamentals/04-valuation-modeling.md)).
- **Forensic & Quality Audit:** Step-wise DuPont ROE decomposition, ROIC vs. WACC economic-profit spread, CFO/PAT cash-conversion check, Beneish-style accrual red flags, and footnote/related-party audit ([3.2](../p3-fundamentals/02-ratios-dupont-quality.md), [3.3](../p3-fundamentals/03-tvm-wacc-capm.md)).
- **Triangulated Valuation:** Intrinsic DCF (FCFF/FCFE with explicit WACC build and terminal-value sanity check), relative multiples (EV/EBITDA, P/E, P/B vs. peer regression), and Bull/Base/Bear scenario matrix ([3.4](../p3-fundamentals/04-valuation-modeling.md)).
- **12-Page Institutional Research Report:** Structured to institutional standards ([7.3](../p7-derivatives-governance/03-hedging-research-reports.md)) with Executive Summary, Industry Structure, Competitive Moat, Financial Forecast, Valuation Football Field, Key Risks, and Catalysts.
- **SEBI Disclosure & Ethics Annex:** Full compliance checklist per SEBI (Research Analysts) Regulations—ownership disclosure, compensation independence, rating definitions, and price-target horizon ([7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md)).

---

### Track TA — Technical Analyst (CFTe II Track)

**Target Role:** Technical analyst, prop-desk chart strategist, multi-asset execution specialist.

**Core Objective:** Deliver a CFTe Level II-caliber constructed chart analysis package combined with a quantitative verification of your core indicator rule set.

**Mandatory Deliverables:**
- **Multi-Timeframe Constructed Chart Package (3 Assets):** Weekly, daily, and intraday/tactical charts for (a) an equity index (e.g., NIFTY 50), (b) a liquid single-name stock, and (c) an FX or commodity contract (e.g., USD/INR or Gold).
- **Complete Technical Synthesis:** Dow Theory primary/secondary trend classification, horizontal and dynamic support/resistance, candlestick structure, classical patterns with measured-move targets, gap classification, volume-price confirmation, market breadth/sentiment, and primary/alternate Elliott Wave counts ([4.1](../p4-technical/01-dow-trends-candlesticks.md)–[4.4](../p4-technical/04-elliott-psychology-terminal.md)).
- **Actionable Trade Plan:** Entry trigger, hard invalidation stop-loss, partial profit-taking levels, position size for fixed `1%` account risk, and Reward-to-Risk ratio (`>= 2.0`).
- **Systematic Indicator Backtest:** Code one core indicator setup (e.g., volatility-filtered moving-average regime or RSI-divergence filter, [4.3](../p4-technical/03-indicators-math.md)) in `Decimal`, run out-of-sample tests across at least 5 years of daily data ([5.4](../p5-quant/04-backtesting-overfitting-dsr.md)), and report honest net expectancy after slippage and taxes.

---

### Track IA — Investment Advisory & Wealth Planning

**Target Role:** Investment adviser trainee, wealth management associate, multi-asset financial planner.

**Core Objective:** Build a fiduciary-grade wealth plan and multi-asset portfolio mandate for a realistic client household with explicit tax, inflation, liquidity, and behavioral guardrails.

**Mandatory Deliverables:**
- **Client Discovery & Risk Profile:** Separation of **Risk Capacity** (balance sheet, cash-flow stability, time horizon) from **Risk Tolerance** (behavioral drawdown limit), plus liquidity reserve and insurance adequacy check.
- **Investment Policy Statement (IPS):** Strategic Asset Allocation across Indian equities/index funds, G-Secs/target-maturity bond funds (with Macaulay/Modified Duration matched to goal horizons, [1.4](../p1-foundations/04-fixed-income-instruments.md), [2.3](../p2-macro/03-bonds-yields-duration-convexity.md)), Gold/SGBs, and REITs/InvITs ([1.5](../p1-foundations/05-funds-alternatives.md)).
- **Cost, Tax & Rebalancing Simulator:** `Decimal` projection of real post-tax, post-expense-ratio wealth under base, stagflation, and sequence-of-returns crash scenarios, comparing calendar vs. threshold rebalancing bands (`±5%`).
- **Fiduciary Compliance & Fee-Disclosure Memo:** Written client-facing fee schedule (Fixed Fee vs. AUA cap under SEBI IA Regulations), conflict-of-interest segregation between advisory and distribution, and suitability audit trail ([7.4](../p7-derivatives-governance/04-sebi-regulation-ethics.md)).

---

## 3. Sixteen-Week Capstone Execution Schedule

Whether you complete the capstone solo or in a cohort, follow this strict 16-week cadence so research never collapses into last-minute formatting:

| Phase | Weeks | Core Milestone | Gate / Deliverable |
| :--- | :--- | :--- | :--- |
| **1. Charter** | Weeks 1–2 | Track selection, blank-page thesis charter, data-source audit | 1-page Capstone Charter + clean data schema |
| **2. Core Build** | Weeks 3–6 | Build 3-statement model, `Decimal` engine, macro scorecard, or IPS | Reconciled v1 engine passing unit & sanity checks |
| **3. Live Run / Stress** | Weeks 7–12 | 12-week LS-PM paper book running; Quant walk-forward/DSR; TA live logs | Weekly time-stamped logs + adversarial red-team audit |
| **4. Synthesis** | Weeks 13–14 | Institutional memo, charts, attribution report, SEBI disclosure annex | Freeze final report + reproducible artifact bundle |
| **5. Feynman Defense** | Weeks 15–16 | 30-minute live panel defense + written post-mortem on feedback | Signed rubric score (`>= 75/100`, min `12/20` per pillar) |

> **Note for Track LS-PM:** Start your 12-week live paper book in **Week 3** (Weeks 3–14) so you have 12 full weeks of time-stamped mark-to-market observations before the Week 15–16 defense.

---

## 4. Unified Five-Pillar Grading Rubric

All five tracks are graded on the same **100-point institutional standard**. To pass, you must score **at least 75/100 overall** AND **at least 12/20 on every single pillar**—a brilliant return curve with zero risk controls or broken compliance fails automatically.

| Pillar | Weight | What Earns 18–20 (Institutional Grade) | Automatic Fail Trigger (`< 12`) |
| :--- | :---: | :--- | :--- |
| **1. First-Principles Clarity** | 20 | Explains every driver, macro link, and valuation bridge in plain language without hiding behind buzzwords. | Recites textbook formulas without knowing what breaks them. |
| **2. Quantitative Exactness** | 20 | 100% `Decimal` precision; accounting identities, exposure totals, and P&L attribution reconcile to `0.00`. | Uses binary floats for money, unlinked hardcodes, or unreconciled P&L. |
| **3. Risk & Failure-Mode Honesty** | 20 | Explicit stop/invalidation levels, tail-risk stress tests, transaction-cost decay, and candid loss analysis. | Cherry-picked time window, omitted slippage, or "no downside" framing. |
| **4. Governance & Auditability** | 20 | Reproducible scripts, clean data citations, time-stamped logs, and complete SEBI ethics/disclosure annex. | Look-ahead bias, unverifiable numbers, or missing conflict disclosures. |
| **5. Live Feynman Defense** | 20 | Survives 5 levels of "why?" interrogation calmly; admits unknowns honestly instead of bluffing. | Bluffs under questioning or cannot reproduce a core calculation live. |

---

## 5. Exact `Decimal` Capstone Scorer & Attribution Check

Use this reference script inside your [Tantra Environment](../front/tantra-environment.md) to verify both your **5-pillar rubric gate** and your **LS-PM P&L attribution reconciliation** before defense day. Notice the strict `Decimal` discipline—zero floats anywhere.

```python
from decimal import Decimal, ROUND_HALF_UP

QUANT = Decimal("0.01")


def evaluate_capstone_rubric(scores: dict[str, Decimal]) -> tuple[bool, Decimal, str]:
    required_pillars = (
        "first_principles_clarity",
        "quantitative_exactness",
        "risk_and_failure_honesty",
        "governance_and_disclosure",
        "live_feynman_defense",
    )
    total = Decimal("0")
    failed_pillars: list[str] = []

    for pillar in required_pillars:
        score = scores[pillar]
        if score < Decimal("0") or score > Decimal("20"):
            raise ValueError(f"Score out of bounds for {pillar}: {score}")
        if score < Decimal("12"):
            failed_pillars.append(pillar)
        total += score

    passed = total >= Decimal("75") and not failed_pillars
    if passed:
        verdict = "PASS — Institutional Defense Cleared"
    elif failed_pillars:
        verdict = f"FAIL — Below 12/20 floor in: {', '.join(failed_pillars)}"
    else:
        verdict = "FAIL — Overall score below 75/100 threshold"
    return passed, total.quantize(QUANT, rounding=ROUND_HALF_UP), verdict


def reconcile_ls_pm_attribution(
    total_pnl_inr: Decimal,
    long_alpha_inr: Decimal,
    short_alpha_inr: Decimal,
    beta_pnl_inr: Decimal,
    costs_and_carry_inr: Decimal,
) -> tuple[bool, Decimal]:
    """Verify Long Alpha + Short Alpha + Beta - Costs reconciles exactly to Total P&L."""
    explained = long_alpha_inr + short_alpha_inr + beta_pnl_inr - costs_and_carry_inr
    residual = (total_pnl_inr - explained).quantize(QUANT, rounding=ROUND_HALF_UP)
    return residual == Decimal("0.00"), residual


if __name__ == "__main__":
    rubric = {
        "first_principles_clarity": Decimal("17.5"),
        "quantitative_exactness": Decimal("18.0"),
        "risk_and_failure_honesty": Decimal("16.5"),
        "governance_and_disclosure": Decimal("18.0"),
        "live_feynman_defense": Decimal("16.0"),
    }
    ok, total_score, msg = evaluate_capstone_rubric(rubric)
    print(f"Rubric Result: {total_score}/100 -> {msg} (passed={ok})")

    reconciled, diff = reconcile_ls_pm_attribution(
        total_pnl_inr=Decimal("142500.00"),
        long_alpha_inr=Decimal("98400.00"),
        short_alpha_inr=Decimal("61200.00"),
        beta_pnl_inr=Decimal("4100.00"),
        costs_and_carry_inr=Decimal("21200.00"),
    )
    print(f"LS-PM Attribution Reconciled: {reconciled} (residual=₹{diff})")
```

### Tantra Environment Integration Checklist

Before freezing your capstone repository, run these verification habits from [Tantra Environment](../front/tantra-environment.md):
- Store every raw CSV/JSON input with its fetch date and source URL in a read-only `data/raw/` folder.
- Keep all financial computations strictly in `decimal.Decimal` with explicit rounding rules (`ROUND_HALF_UP` or `ROUND_HALF_EVEN`).
- Export a deterministic Markdown summary + PNG charts from one reproducible script so a panelist can re-run your entire capstone in under 60 seconds.

---

**Next:** [8.2 — Certification Ladder & Mock Exam Sprints (NISM VIII/XV, CFTe, CMT)](02-certification-sprints.md)
