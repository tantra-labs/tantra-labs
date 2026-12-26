# Training & Certification Materials — Index

Curricula, syllabi, and first-principles Feynman-method training materials for
the Tantra capital markets, quantitative research, and institutional long-short
trading programs.

| Doc | Description |
|---|---|
| **Book — [Tantra Capital Markets & Quantitative Trading — The Feynman Edition](book/book/index.html)** | mdBook rendering of the complete first-principles curriculum (source in `book/src/`). Structured around the **4-Step Feynman Learning Loop** (Plain-English Mental Model → Derive the Engine in exact `Decimal` → Break the Model → Blank-Page Teach-Back & Tantra Verification Lab). Covers **Instruments** (equities, bonds, T-bills, funds/ETFs, REITs/InvITs, FX, commodities, derivatives, SLBM), **GDP & Macroeconomics** (output gap, rate-of-change dynamics, IIP, PMI, CPI/WPI, RBI/Fed policy), **Bonds Deep Dive** (YTM, clean/dirty pricing, duration, convexity, DV01, yield-curve regimes, credit spreads), **Fundamentals & 3-Statement Valuation**, **Technical Analysis (CFTe I/II)**, **Quantitative Analysis** (fat tails, OLS/ANOVA, cointegration, Fama-MacBeth factors, IC/IR, walk-forward, Monte Carlo, Deflated Sharpe, VaR/CVaR, Kelly, Risk Parity), **ITPM Institutional Process & Long-Short Trading** (retail vs pro edge, top-down macro-to-micro funnel, variant perception, gross/net/beta-neutral exposure, pairs/relative value, volatility sizing, attribution), **Derivatives & SEBI Governance**, and **5 Specialization Capstones + Certification Sprints**. |
| **Book — [The Investor's Study: Reading List](../reading-list/book/book/index.html)** | mdBook study guide over the curated 126-book investing library, organized macro→micro in 8 parts + appendices. Source in `../reading-list/src/`. |
| [Curriculum — High School Passout Track](curriculum-high-school-passout.md) | Program overview, certification alignment (NISM Series VIII, NISM Series XV, CFTe I/II, CMT), and historical syllabus synthesis consolidating NISM PGP (PM+IA+RA), NIFM RA, IFMC NISM XV, and CFTe I/II into the unified Feynman mdBook. |
| [Feynman Authoring Spec](book/CONTENT-SPEC.md) | Binding 4-Step Feynman Loop authoring spec, Zero-Floats (`decimal.Decimal`) policy, no-KaTeX ASCII math convention, and verified Tantra Python API cheat sheet. |

## Book Map (`book/src/SUMMARY.md`)

- **Front Matter** — Course Home, The Feynman Way of Learning, Prerequisites/Assessment, Tantra Exact-Decimal Lab Setup
- **Part I — First Principles: Math, Markets & Instruments** (`1.1`–`1.6`)
- **Part II — Macroeconomics: GDP, Inflation, Bonds & Cross-Asset Regimes** (`2.1`–`2.4`)
- **Part III — Fundamental Analysis, Valuation & Financial Modeling** (`3.1`–`3.4`)
- **Part IV — Technical Analysis & Execution Mechanics** (`4.1`–`4.4`)
- **Part V — Quantitative Analysis & Systematic Research** (`5.1`–`5.5`)
- **Part VI — ITPM Institutional Process & Long-Short Trading** (`6.1`–`6.5`)
- **Part VII — Derivatives, Hedging, Research Output & SEBI Governance** (`7.1`–`7.4`)
- **Part VIII — Capstones, Certification Sprints & Appendices** (`8.1`–`8.5`)

## Building the Course Book (mdBook)

```bash
cd docs/training/book
mdbook build        # static site → docs/training/book/book/
mdbook serve        # live preview at http://localhost:3000
```
