# Prerequisites, Study Rhythm & Assessment

This course is built to take a Class 12 passout (or a career switcher / graduate
wanting institutional rigor) from zero finance background to exam-ready,
quant-literate, and portfolio-competent.

## 1. Entry Prerequisites & Week-0 Self-Audit

No prior finance, accounting, economics, or statistics degree is assumed. You
need only high-school comfort with basic arithmetic and the discipline to keep
a daily Feynman Notebook and paper-trading journal.

| Domain | Required minimum | Where gaps are closed |
|---|---|---|
| Arithmetic | Fractions, percentages, ratios, exponents, negative numbers | Chapter 1.1 bootcamp |
| Algebra | Rearranging linear equations (solving `a·x + b = c`) | Chapter 1.1 + 3.3 |
| Computing | Running Python scripts in a terminal; basic spreadsheet cells | [Tantra Lab Setup](tantra-environment.md) |
| Statistics & Quant | **None assumed** — built from first principles | Part V (Chapters 5.1–5.5) |
| Finance & Markets | **None assumed** — built from zero | Part I (Chapters 1.1–1.6) |

### 3-Minute Readiness Check

Tick honestly (there is no failing score — unchecked items simply tell you where
to slow down in Part I):

- [ ] I can compute `15%` of `₹40,000` without a calculator (`₹6,000`).
- [ ] I can explain why a `50%` loss requires a `100%` gain to break even.
- [ ] I can open a terminal and run `python3 --version`.
- [ ] I am willing to trade **simulated paper money only** during this course.
- [ ] I can dedicate a consistent weekly rhythm (full-time ~25–30 hrs/wk over
      14–16 months, or part-time ~12–15 hrs/wk over 28–32 months).

## 2. Program Learning Outcomes (PLOs)

By completing Parts I–VIII, you will be able to:

1. **PLO-1 (Instruments & Microstructure):** Classify and explain every major
   financial instrument (equity, debt, money market, funds/ETFs, REITs/InvITs,
   FX, commodities, futures, options, swaps, SLBM) and trace an order through
   exchange matching, clearing, margining, and T+1 settlement.
2. **PLO-2 (Macro & Bonds Engine):** Interpret GDP growth *rate of change*,
   output gap, IIP, PMI, CPI/WPI, and RBI/Fed policy; price bonds from scratch;
   compute YTM, Macaulay/Modified duration, convexity, DV01, and credit spreads;
   map the 4 macro regimes across bonds, equities, FX, and commodities.
3. **PLO-3 (Fundamentals & Valuation):** Dissect income statements, balance
   sheets, cash flows, annual reports, and DRHPs; run DuPont and ROIC forensics;
   compute WACC and CAPM; value companies via DDM, DCF, EV/EBITDA, and SOTP; and
   build a balanced 3-statement financial model.
4. **PLO-4 (Technical Craft & Execution):** Apply Dow Theory, market structure,
   candlesticks, chart patterns, gaps, volume, cycles, Elliott Wave, and derive
   every major technical indicator mathematically (CFTe I/II level), while
   executing disciplined paper trades.
5. **PLO-5 (Quantitative Research):** Characterize fat-tailed return series, run
   OLS/ANOVA and cointegration tests, build cross-sectional factor models
   (Fama-MacBeth, IC/IR), validate strategies with walk-forward, Monte Carlo,
   and Deflated Sharpe Ratio, and size risk with VaR/CVaR, Kelly, and Risk Parity.
6. **PLO-6 (ITPM Long-Short Portfolio Management):** Run an institutional
   top-down macro-to-micro idea funnel; separate alpha from beta; structure
   gross/net/beta-neutral long-short books and pairs trades; size by volatility;
   control correlation; and attribute long-book vs short-book P&L.
7. **PLO-7 (Derivatives & SEBI Governance):** Price futures and options (put-call
   parity, Black-Scholes, Greeks), design portfolio hedges, write institutional
   research reports, and operate strictly inside SEBI regulations and ethics.

## 3. Recommended Pacing & Weekly Feynman Rhythm

| Phase | Parts | Full-time weeks | Target milestone |
|---|---|---|---|
| **Block 1 — Plumbing & Macro** | Parts I–II | Weeks 1–16 | Instrument fluency + Macro/Bond exam |
| **Block 2 — Value & Price** | Parts III–IV | Weeks 17–34 | 3-statement model + **CFTe I** readiness |
| **Block 3 — Quant & Long-Short** | Parts V–VI | Weeks 35–52 | Quant research notebook + Long-Short paper book |
| **Block 4 — Derivatives & Governance** | Part VII | Weeks 53–64 | Options/hedge lab + Research report + **NISM VIII & XV** |
| **Block 5 — Capstone & Sprint** | Part VIII | Weeks 65–80 | Track capstone defense + optional **CFTe II / CMT I** |

### The Weekly 4-Beat Study Loop

1. **Read & Model (Days 1–2):** Read one chapter slowly. Stop after Step 1 and
   verify the analogy makes sense before reading Step 2's math.
2. **Code & Perturb (Days 3–4):** Run the chapter's Tantra Lab in `Decimal`.
   Change inputs, predict outputs before running, and log surprises.
3. **Blank-Page Teach-Back (Day 5):** Close the book. Complete the chapter's
   Feynman Blank-Page Checkpoint in your notebook. Fix every hesitation.
4. **Practice, Quiz & Journal (Day 6):** Solve all practice problems without
   peeking at solutions, score the quiz table, and update your weekly macro and
   paper-trading journal.

## 4. Assessment & Grading Scheme

| Component | Weight | What proves mastery |
|---|---|---|
| **Feynman Notebook & Labs** | 25% | Blank-page teach-backs, modified `Decimal` lab scripts, weekly journal |
| **Block Mid-Terms** | 15% | Written derivations + short-answer mechanism checks (no blind guessing) |
| **Block End-Terms** | 30% | Applied problems (bond duration, DCF, regression, long-short sizing, charts) |
| **Portfolio Deliverables** | 20% | 3-statement model, live research report, 12-week long-short paper book, track capstone |
| **Certification Mocks** | 10% | Timed NISM VIII, NISM XV, and CFTe I mock exams |

**Mastery grades:** `>= 90%` Distinction (`A+`), `80–89%` (`A`), `70–79%` (`B+`),
`60–69%` Pass (`B`), `< 60%` Repeat Feynman loop & re-sit.

**Three non-negotiable gates:**
1. Every monetary/rate/price calculation in submitted Python code must use
   `decimal.Decimal` — zero binary floats.
2. Every trade idea in the paper journal must specify thesis, catalyst,
   invalidation/stop, volatility-adjusted size, and post-trade review.
3. Every certification mock sprint must clear the target exam pass bar before
   booking the official exam slot.

**Next:** [Tantra Platform & Exact-Decimal Lab Setup](tantra-environment.md)
