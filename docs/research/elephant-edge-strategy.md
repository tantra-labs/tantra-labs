# Elephant Edge Strategy — Research Report

**Scope:** Intraday price-action + smart-money (institutional / market-maker) support–resistance system for Indian indices/stocks, typically anchored after the first 1-minute candle of the session, plus a concrete plan to strengthen it with option-chain, open-interest, dealer-positioning (GEX), and the **mid-month (15th $\pm$ 1 day) institutional reversal cycle**.

**Date:** 2026-11-13 (revised 2026-12-25: clean-room reverse-engineering pass, §12 added)
**Status:** Research / design input — not a trading recommendation.

> **How to read this document.** **§12 (Implementation specification) is normative**: an implementer builds from §12 alone, and where §12 disagrees with an earlier section, §12 wins. §1–§11 are background, history and earlier hypotheses. The 2026-12-25 pass corrected several factual claims in §1–§11 (listed in §12.0.4); claims that could not be traced to a public source are now marked *unverified*.
>
> **Clean-room boundary.** Everything here comes from public vendor descriptions, public third-party write-ups, open-source community scripts, this repo's own code and our own NSE data. No protected or invite-only Pine source was obtained, decompiled or used.

---

## 1. What "Elephant Edge" actually is

The name is used by several unrelated products (corrected 2026-12-25; sources in §12.12):

1. **AlgoBing "Elephant Edge"** (TradingView, invite-only; the publisher was earlier listed as "Signal Algo", and the current script slug still reads `Elephant-Edge-by-Signal-Algo`). The TradingView listing is an *indicator only*: it says it "does not generate buy or sell signals" and highlights a candle in yellow when the optional filters line up at a zone. AlgoBing's own blog describes a separate *strategy* version with automatic stop orders, stops and targets. Three modules: (a) percentile S/R zones built from previous sessions' intraday range behaviour and projected around the **session open**; (b) round-number strike levels; (c) previous-day OHLC. Intraday only (1–15 min charts). Later releases added Marubozu detection, a candle-size filter, a daily pivot, a higher-timeframe trend background, "four dynamic S/R levels per session" and Daily/Weekly/Monthly session choices.
2. **Elephant Club "Elephant Edge"** (operated by Pehchaan Media; associated in third-party write-ups with the educator Tanisha Garg). Public facts are thin: the club's page lists **Version 1 only**, given to eligible community members through broker-partner referral. Video summaries mention a **green zone**, a second zone, a **blue line** that acts as support/resistance, and optional **bull/bear signals** that can be switched off. The zones are used for entry, stop and target. **No public source gives the formulas.** The "two supports and two resistances from the 09:15–09:16 1-minute candle close" description comes from this project's brief (user observation) and is unverified publicly. *Unverified (no public source found):* the earlier claims that Elephant Club published v2/v3, a "Plus-Two" rule, a 6-candle time-stop, 3R/4R/5R milestones and a mid-month (15th ± 1) rule. They are kept as **design choices of this project**, not as vendor facts.
3. **TWD Elite "Elephant Edge V3"** — a different invite-only vendor. It clusters swing highs/lows into live S/R zones ("pure price action", no signals). Earlier drafts wrongly treated this "V3" as a later Elephant Club version.
4. **Oliver Velez's "elephant bar" concept** — a candle with a very large solid body (≈50–70%+ of the candle range, range ≥ 1.5×ATR) and small wicks. This is the *institutional footprint* idea behind the name: institutions split large orders, so a fat-bodied expansion candle is their unavoidable signature (*"an elephant cannot sneak into a swimming pool without displacing water"*). A green elephant bar = heavy institutional buying; a red one = heavy selling.

The project brief asks for "two support and two resistance zones from the 1m candle close of every day, with 3R and 4R/5R targets, plus mid-month 15th ± 1 day reversals". It also states the goals: **determine direction, generate buy/sell signals, identify operator / smart-money entry, and avoid the operator's stop-loss hunt**. §12 combines the AlgoBing percentile level map (the formula is partly recoverable, §12.2.1) with an Elephant Club-style 1-minute-anchored level map (a pluggable model until observations are fitted, §12.2.2). On top of these it adds explicit smart-money and stop-hunt detectors, a direction engine and a signal state machine.

---

## 2. How the base system works (modules & evolution)

### Module 1 — Elephant Edge S/R zones (dynamic, session-based)
This is the core module and the source of the "two supports / two resistances" ($S_1, S_2$ and $R_1, R_2$), implemented in two complementary ways across versions:

```
                  =============================  Resistance Zone 2 (R2)  [Deep Supply / Blow-off]
                  -----------------------------

                  =============================  Resistance Zone 1 (R1)  [Primary Hurdle / 3R Target]
                  -----------------------------
                                ▲
                                │  Range Expansion (25/35 & 63/74 Percentiles
                                │  OR 1.618x / 2.618x 1-min Anchor Range)
                                ▼
         [ 09:15-09:16 1-min Candle Anchor ] ---> Session Equilibrium (C_1min)
                                ▲
                                │  (Avoid / Chop Mid-Zone between S1 and R1)
                                ▼
                  -----------------------------
                  =============================  Support Zone 1 (S1)     [Primary Demand / 3R Target]

                  -----------------------------
                  =============================  Support Zone 2 (S2)     [Deep Liquidity / Panic Flush]
```

- **Method 1A — Historical Session-Range Percentiles (AlgoBing):**
  - Tracks **historical intraday session ranges** (prior N sessions' price expansion behavior).
  - Computes **percentile distances** of price movement from the session open, from that history.
  - Projects the zones **symmetrically above and below the current session open**. AlgoBing anchors on the session open, not on the 1-minute close (corrected 2026-12-25).
  - Example inputs from the vendor blog (user-configurable): "Level 1, 2, 3, 4 … e.g. 25/35 and 63/74", with "lower-percentile zones (e.g. 25th–35th) → support, upper-percentile zones (e.g. 63rd–74th) → resistance". *What distribution the percentiles are taken over is not published.* The repo's earlier reading (P25/P35 of the downside excursion for support, P63/P74 of the upside excursion for resistance) gives badly lopsided levels: S1 is touched on 76% of sessions but R1 on only 39% (§12.8.2). §12.2.1 adopts the "signed pooled excursion" reading: the support box spans P25–P35 and the resistance box spans P63–P74 of one signed distribution. This makes 25↔74 and 35↔63 near-mirror quantiles and gives symmetric touch rates.
- **Method 1B — 1-Min Anchor Volatility / Fibonacci Projection (in-repo hypothesis; *unverified*, no public source):**
  - Locks the **first 1-minute candle close ($C_{1\text{min}}$ at 09:16:00 IST)** and effective range $\text{Range}_1 = \max(H_1 - L_1, \text{ATR}_{14})$.
  - Computes zone centers at **$1.618 \times \text{Range}_1$ ($S_1, R_1$)** and **$2.618 \times \text{Range}_1$ ($S_2, R_2$)** around $C_{1\text{min}}$, with zone thickness $\text{Buffer} = \max(0.382 \times \text{Range}_1, 0.25 \times \text{ATR}_{14})$.
- In both methods, zones are drawn as **bands (colored boxes), not single lines**, are **session-fixed** (reset every day), and **expand/contract automatically** with changing volatility.

### Module 2 — Previous-Day OHLC zones
- Plots prior day Open / High / Low / Close (PDH / PDL / PDC) as fixed intraday reference lines.
- Rationale: widely watched by traders and institutions → common reaction, balance, or stop-hunt decision points.
- Optional **candle-touch filter**: entry allowed only if a candle actually pierces one of these levels (e.g., long only after price trades below yesterday's close/low and recovers).

### Module 3 — Strike-price / round-number zones (F&O)
- Plots horizontal levels at fixed **strike intervals** (e.g., every 50 points on Nifty, 100 points on Bank Nifty) around the session open.
- Rationale: round numbers and standard option strikes are **liquidity clusters / psychological levels**.
- `touchLower` / `touchUpper` flags: a buy is valid only if a candle pierced the *lower* strike band; a sell only if it pierced the *upper* band. The strategy then either breaks out of the band or rebounds off it.
- **Important:** this module approximates strikes *geometrically* — it does **not** read actual option open interest. That is exactly the weakness the strengthening plan in §4 addresses (snapping zones to actual OI walls).

### Version evolution (v1 → v2 → v3) — *unverified project taxonomy*

> 2026-12-25: no public source supports this v1→v2→v3 table for any one vendor. Elephant Club publicly lists only Version 1; "Elephant Edge V3" is TWD Elite's separate product. The table is kept as the project's own feature roadmap.

| Feature | Elephant Edge v1 | Elephant Edge v2 (2.0) | Elephant Edge v3 / EE+ |
| :--- | :--- | :--- | :--- |
| **Primary Logic** | 1-min Opening Candle + ATR/Percentile Zone expansion. | Added false-breakout filters, "Avoid / Chop Mid-Zone", & **15th $\pm$ 1 day mid-month reversal window**. | Full modular suite with strike-wall snapping, mid-month cycle pivot, & automated R-target visualizers. |
| **Noise Filtering** | Basic ATR threshold for Elephant Bars ($> 1.5 \times \text{ATR}$). | Momentum confirmation (RSI > 60 / < 40) + Minimum 50% candle body ratio. | Multi-timeframe confluence (15m macro trend + 5m confirmation + 1m execution). |
| **Trap Avoidance** | High failure rate on sideways/low-volatility days. | Introduces **"Plus-Two" candle confirmation** and **6-Candle time-stop**. | Volatility contraction detection + Option-Chain $\Delta\text{OI}$ / GEX / FII-cycle gating. |

### Entry, exit, and R-multiple mechanics (3R, 4R, 5R)
- **Entry types (AlgoBing strategy version, per vendor blog):** "Entry Type 1 or 2" switches between *breakout* and *crossover* logic; Buy-only / Sell-only; optional "Alternate Mode" (forces long/short alternation). Orders are **stop orders beyond the signal candle** (long: signal-candle high + buffer points; short: low − buffer). Stop/target types: fixed points, candle high/low, percentage, risk-reward multiple, ATR trailing, reverse breakout. Example windows: entry 09:15–14:30, exit 15:10–15:30 IST. Breakout/Reversal/Retest as three kinds is this project's taxonomy (`tantra-core` `SignalKind`), not a vendor fact.
- **"Plus-Two" confirmation rule:** After an Elephant Bar breaks a zone, require 1–2 follow-through candles sustaining outside the zone boundary before triggering, filtering out early-morning fakeouts.
- **Candle-structure validation:** Marubozu / Elephant Bar detection (body ≥ 50–60% of range, range ≥ 1.5×ATR), hammer/shooting-star wicks (wick:body ratio), Doji avoidance, all auto-scaling with volatility.
- **Volume & Order-Flow participation:** highlights/rewards candles near zones that occur on a volume spike ($\ge 1.5\times$ 20-bar average) and strong Cumulative Volume Delta ($|\text{CVD}| \ge 65\%$ of bar volume) so liquidity-vacuum bars are rejected.
- **Standardized $1R$ Risk & Asymmetric Payouts ($3R, 4R, 5R$):**
  - Initial Stop Loss ($\text{SL}$) is anchored strictly **outside the outer zone boundary + buffer** ($1R = |\text{Entry} - \text{SL}_{\text{zone}}|$).
  - **$3R$ Milestone (Base Intraday Target):** The geometric spacing between $S_1 \leftrightarrow R_1$ or $R_1 \leftrightarrow R_2$ is calibrated to yield $\approx 3R$. Book 50–75% of the position at $3R$ and trail the remaining stop to breakeven.
  - **$4R / 5R$ Milestones (Trend / Squeeze Runners):** Extended targets achieved on short-gamma / short-covering trend days by trailing the stop along ATR or newly formed zones.
- **The "6-Candle Rule" (Time-Stop):** If an open trade fails to reach $\ge 0.5R\text{--}1.0R$ progress within 6 bars (e.g., 30 minutes on a 5-min chart), scratch/exit at market to protect option buyers from theta decay.
- **Timing:** entry window (e.g., 09:20–14:30 IST, avoiding the 09:15–09:16 opening tick noise), square-off window (15:10–15:15 IST), max trades/day.

### Where the "first 1m candle" rule comes from
During the first 60 seconds (09:15:00–09:16:00 IST), uncalibrated retail market orders collide with institutional pre-market VWAP/iceberg execution algorithms:
- **Institutional Absorption (Accumulation):** Retail panic-sells a gap down, while institutions absorb all market sells into passive buy icebergs → long lower wick or high close.
- **Institutional Distribution:** Retail euphoria buys a gap up, while institutional algos unload inventory → rejection upper wick.
The close at **09:16:00 IST** represents the **first true equilibrium price cleared by institutional smart money** after digesting overnight gap noise.

---

## 3. The smart-money reasoning (who we are tracking)

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                             MARKET PARTICIPANT DYNAMICS                          │
├──────────────────────────────────────────────────────────────────────────────────┤
│ 1. Institutional Option Sellers (Prop Desks & High-Frequency Market Makers)      │
│    - Role: Provide liquidity, collect theta, delta/gamma hedge in futures/cash.  │
│    - Behavior: Defend strike barriers (Heavy Call/Put OI).                       │
│    - Impact: They establish the S1, S2, R1, R2 Elephant Zones.                   │
├──────────────────────────────────────────────────────────────────────────────────┤
│ 2. Directional Smart Money (FIIs, Institutional Asset Managers, Quant Funds)      │
│    - Role: Initiate large multi-day or aggressive intraday directional campaigns. │
│    - Behavior: Absorb supply at demand zones; force short-covering squeezes.     │
│    - Impact: They create the Elephant Breakout Bars and trigger 3R - 5R runs.    │
├──────────────────────────────────────────────────────────────────────────────────┤
│ 3. Retail Participants ("Dumb Money" / Liquidity Providers to Smart Money)       │
│    - Role: 85%+ are net option buyers; trade emotional breakout chasing.         │
│    - Behavior: Cluster stop-losses at obvious wicks and previous day highs/lows.  │
│    - Impact: Their stop orders serve as exit/entry liquidity for institutional   │
│              accumulation and distribution (Stop Hunts / Traps).                 │
└──────────────────────────────────────────────────────────────────────────────────┘
```

### Core failure modes of pure price-action Elephant Edge (without OI/GEX)

| Failure Mode | Pure Price-Action Behavior | Underlying Derivatives Reality |
| :--- | :--- | :--- |
| **False Breakout Trap at $R_1$** | Large Elephant candle closes above $R_1$; triggers a long breakout signal. | Call writers aggressively add contracts at the strike ($\Delta \text{OI}_{\text{Call}} \gg 0$). Dealers absorb buying; market reverses into a bull trap. |
| **Zone Drift (Strike Mismatch)** | Mathematical projection places $R_1$ at e.g. 24,037 based on ATR/percentiles. | Real institutional liquidity sits at the round strike 24,000 or 24,050. Entry and SL are misaligned with the actual wall. |
| **Failed $3R/5R$ Momentum Runs** | Indicator forecasts an expansion to $4R$ or $5R$; price stalls at $1.2R$. | Net dealer gamma is strongly positive ($\text{GEX} > 0$) and no short-covering exists to fuel the expansion. |
| **Premature Stop-Out at $S_1$** | Price wicks 5 points below $S_1$, hitting SL, then reverses sharply higher. | Dealers conducted a liquidity sweep into the strike's option-premium buffer before defending heavy Put OI. |

---

## 4. Strengthening with option chain, open interest, dealer positioning, and the Mid-Month (15th $\pm$ 1 day) Reversal Cycle

The stock indicator's strike module is geometric only. The real strength comes from overlaying **actual derivatives positioning** and **institutional calendar cycles**.

```
+-----------------------------------------------------------------------------------+
|                           ELEPHANT EDGE + OI ENGINE                               |
+-----------------------------------------------------------------------------------+
|  1-Min Opening Anchor (09:16 IST)  +  Option Chain Snapshot (Strikes, OI, GEX)     |
+-----------------------------------------------------------------------------------+
                                         │
        ┌────────────────────────────────┼────────────────────────────────┐
        ▼                                ▼                                ▼
[ Dynamic Zone Snapping ]       [ Regime Filter (GEX) ]        [ Mid-Month Cycle Gate ]
Snap R1/R2 to Max Call OI       Positive Gamma: Mean-Revert    Date in 15th ± 1d Window
Snap S1/S2 to Max Put OI        Negative Gamma: Breakout       + 1st-Half Stretch >= 2.5 ATR
        │                                │                                │
        └────────────────────────────────┼────────────────────────────────┘
                                         ▼
                        [ Execution & Validation Engine ]
                  - Plus-Two Rule + Delta-OI Velocity Check
                  - Short-Covering Confirmation for 3R / 5R Extensions
                  - Rejection Confirmation via Heavy Premium Writing
                  - 6-Candle Stagnation Time-Stop
```

### Layer A — Dynamic Strike Snapping & OI Walls (real strike-based S/R)
- **Highest Call OI strike above spot = resistance; highest Put OI strike below spot = support.**
- Mechanism: option writers defend these strikes; as spot approaches a put wall, put sellers' delta-hedging **buys** futures (creating a floor); near a call wall, call sellers' hedging **sells** futures (creating a ceiling).
- **Dynamic Zone Snapping:** When an Elephant zone ($R_1, R_2, S_1, S_2$) falls within $\pm 1\text{--}1.5$ strike intervals of a major Call/Put OI wall, **snap the zone center to the OI wall strike** and set the band thickness to encompass the strike $\pm$ dealer hedging buffer.
- For intraday: use the **nearest weekly expiry**; take the **top-2 call OI strikes above spot and top-2 put OI strikes below spot** → this directly gives the "two resistance / two support" analogue in strike space.

### Layer B — Change in OI ($\Delta\text{OI}$): breakout squeeze vs trap gatekeeper
Static OI is a stale photograph; the intraday question is whether a wall is being **reinforced (defended) or abandoned (squeezed)**:

```
                             [ Resistance Zone 2 (R2) ]
                                         ▲
                                         │  (Institutions forced to hedge)
                                         │  Short-Covering Velocity -> 4R / 5R
                             [ Resistance Zone 1 (R1) ]
                  ▲                      ▲
                  │ Price Breakthrough   │ Call OI Drops (Writers Flee: Delta-OI < 0)
                  │                      │
       ========================================================================
                      INSTITUTIONAL SUPPLY WALL (Strike K = Max Call OI)
       ========================================================================
                  ▲                      ▲
                  │ Price Touches Zone   │ Call OI Surges (Writers Defend: Delta-OI > 0)
                  │                      │
                             [ Rejection back to Mid / S1 (3R) ]
```

- Classify by the 4-scenario OI + price matrix:
  - OI ↑ + premium ↑ = **long build-up** (bullish directional buying)
  - OI ↑ + premium ↓ = **short build-up / writing** (defensive — wall being actively reinforced)
  - OI ↓ + premium ↓ = **long unwinding**
  - OI ↓ + premium ↑ = **short covering** (writers capitulating — wall dissolving)
- **Actionable Gatekeeper Rules:**
  - **Zone Reversal (Fading $S_1 / R_1$ for $3R$):** Require $\Delta\text{OI}_{\text{Put}} > 0$ at $S_1$ (Put writers defending floor) or $\Delta\text{OI}_{\text{Call}} > 0$ at $R_1$ (Call writers capping upside).
  - **Zone Breakout (Targeting $4R / 5R$ runners):** Require **short-covering ($\Delta\text{OI}_{\text{Call}} < 0$ at $R_1$ for bull breakouts; $\Delta\text{OI}_{\text{Put}} < 0$ at $S_1$ for bear breakdowns)**. If $\Delta\text{OI}_{\text{Call}} > 0$ during an upside breakout, flag it as a **retail bull trap** and skip/fade.

### Layer C — Local Range Put-Call Ratio (sentiment overlay)
- Rather than only total chain PCR (which can be skewed by deep OTM tail hedges), compute **Local Range PCR** across strikes bounded by $[S_2, R_2]$:
  $$\text{PCR}_{\text{Local}} = \frac{\sum_{k \in [S_2, R_2]} \text{Put OI}_k}{\sum_{k \in [S_2, R_2]} \text{Call OI}_k}$$
- **$\text{PCR}_{\text{Local}} > 1.25$:** Put-writing dominance → firmer support ($S_1$ reversals & $R_1$ breakouts favored).
- **$\text{PCR}_{\text{Local}} < 0.75$:** Call-writing dominance → overhead supply dominates ($R_1$ reversals & $S_1$ breakdowns favored).
- **Volume PCR & PCR Divergence:** Intraday Volume PCR leads OI PCR; if price makes higher highs toward $R_1$ while $\text{PCR}_{\text{Local}}$ drops, a reversal at $R_1$ is high-probability.

### Layer D — Max pain & Intraday Max-Pain Migration (expiry-day magnet)
- The strike where option buyers as a group lose the most at expiry (where writers collect the most premium).
- Reliability is **time-of-day dependent** on expiry day: weak 09:15–12:00 (external drivers dominate), moderate 12:00–14:00, growing 14:00–15:00, strong 15:00–15:30.
- **Intraday Max-Pain Migration:** If the calculated Max Pain strike shifts upward during the morning session, Smart Money is actively migrating its defensive floor higher, confirming accumulation.

### Layer E — Gamma exposure / dealer positioning (the true market-maker layer)
This is the most direct expression of "smart-money / market maker" behavior and the biggest upgrade to the concept:

- **GEX** estimates the aggregate delta-hedging flow dealers must execute per point of underlying move:
  $$\text{Dealer GEX} = \sum_{i} \left(\text{OI}_{\text{Call}, i} \times \Gamma_i - \text{OI}_{\text{Put}, i} \times \Gamma_i\right) \times \text{LotSize} \times S^2$$
- **Long-gamma regime (net GEX > 0):** dealers buy dips / sell rallies → ranges compress, price **pins** near heavily-traded strikes → *mean-reversion* setups at walls are favored (cap targets at $2R\text{--}3R$); breakout trades fail.
- **Short-gamma regime (net GEX < 0):** dealers' hedging amplifies moves → trend days, breakouts follow through, walls break cleanly → *momentum/breakout* setups favored (unlock $4R\text{--}5R$ runner targets); fading the move is how accounts die.
- **Gamma flip level** = spot where net GEX crosses zero. Above it: pin/mean-revert behavior. Below it: trend/amplify behavior. This single number is a regime switch for the whole day's game plan.
- **Call wall / put wall** (largest *gamma* concentration, not raw OI) behave as stronger S/R than raw OI walls because hedging flow is heaviest there.
- **Caveats:** GEX is a *model*, not a disclosure (dealer inventory is assumed, typically "dealers are short calls / long puts"), different platforms can disagree on sign/levels; OI refreshes are delayed/provisional intraday, official at EOD; the map is redrawn daily (hourly on heavy expiry sessions). Always demand confluence with price behavior before trading a gamma level.

### Layer F — IV / IV skew (volatility calibration)
- **ATM IV / India VIX** → expected daily move (≈ spot × IV/√252, or an ATM straddle price). Use it to (a) set zone widths, (b) validate that a $3R\text{--}5R$ target distance is achievable within the session's expected move, (c) skip days where the expected move is too small to overcome costs.
- **IV skew:** steep put skew = downside strikes more defended (support premium); call skew = upside defended. Skew tells you which side of the chain is "backing" your levels.

### Layer G — Futures, CVD & Participant Flows (FII / Pro vs Client)
- **Cumulative Volume Delta (CVD):** Verify that an Elephant Bar has true aggressive order-book participation ($|\text{Buy Vol} - \text{Sell Vol}| \ge 0.65 \times \text{Total Vol}$) rather than a thin liquidity vacuum.
- **Participant-Wise OI (FII & Pro vs Client):** NSE discloses category-wise positioning (FII, Prop Desks, DII, Retail Clients). Align intraday bias with net FII + Pro index-futures and index-options positioning.
- **GIFT Nifty** (early session) as a leading read before/at the open.

### Layer H — The Mid-Month (15th $\pm$ 1 Day) Institutional Reversal Cycle (EE v2 / v3)
> **2026-12-25 status: unverified hypothesis.** No public Elephant Club or AlgoBing source mentions a mid-month rule; it comes from the project brief. The five "mechanics" below are plausible narratives, not tested facts (§12.8 has no test of them yet). §12 therefore carries the window only as an optional context flag (`MidMonthWindow`, weight 0 by default).

The brief flags the **14th–16th of every calendar month** ($15 \pm 1$ day) as a candidate **macro/swing & intraday reversal window**, with these proposed **five structural institutional and derivatives mechanics**:

1. **Monthly Options Half-Life & Theta Inflection ($\approx 14$ DTE):**
   - NSE monthly equity-derivative contracts expire on the **last Tuesday** of the month since 1 Sep 2025 (they expired on the last Thursday before that; BSE uses Thursday). Corrected 2026-12-25; see `SessionPreset::NseSep2025Expiry`. Around the 15th, the monthly contract hits its **halfway mark ($\approx 12\text{--}15$ Days to Expiry)**.
   - On the Black-Scholes theta curve ($\Theta \propto -1/\sqrt{T}$), time decay transitions from linear to **exponential acceleration** right at the 15-day mark. Institutional option writers rotate from wide, passive monthly strangles into aggressive directional defense or unwind losing first-half hedges, triggering sharp trend reversals.
2. **FII Index-Futures Mid-Month Inventory Reset (Long-Short Ratio Extremes):**
   - Foreign Institutional Investors (FIIs) typically run 10–12 trading-day directional campaigns starting from the beginning of the new monthly series (1st of the month).
   - By the **14th–16th**, if the market has trended one-way since the 1st, the **FII Index Futures Long-to-Short Ratio** reaches historical extremes ($\ge 75\text{--}80\%$ net long at tops, or $\le 15\text{--}20\%$ net long at bottoms). Institutions use the mid-month liquidity window to book profits on the first-half trend and reverse positioning for the second half of the series.
3. **DII Domestic SIP Liquidity Deployment Wave (10th–15th Cycle):**
   - In India, automated retail Systematic Investment Plan (SIP) bank mandates cluster in two monthly waves: the **1st–5th** and the **10th–15th** (post-salary credit).
   - Domestic Mutual Funds (DIIs) accumulate tens of thousands of crores of cash between the 10th and 14th and deploy it into index heavyweights around the **14th–16th** to prevent cash drag—routinely absorbing FII selling and forging major mid-month bottoms.
4. **Global Macro & US OPEX / VIX Expiration Alignment:**
   - The **12th–16th** of every month coincides with **US CPI / PPI inflation prints**, **Indian WPI/CPI releases**, **Indian Corporates' Advance Tax outflows** (15th of Mar/Jun/Sep/Dec), and the **Wednesday VIX expiration / Friday US Monthly OPEX** (3rd Friday falls between the 15th and 21st). Global macro quant funds rebalance their Emerging Market (EM) baskets in this exact 3-day window.
5. **W.D. Gann 15-Day / 15-Degree Solar Cycle:**
   - In Gann time-cycle geometry (widely embedded in Indian trading systems), 15 calendar days = $15^\circ$ of solar longitude = half of a 30-day cycle, acting as a primary geometric "Time Cluster" pivot where price-time squaring triggers reversals.

#### How to Instrument the 15th $\pm$ 1 Day Window to Strengthen EE+:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                 MID-MONTH (15th ± 1 DAY) REVERSAL GATEKEEPER                 │
├──────────────────────────────────────────────────────────────────────────────┤
│ 1. Calendar Check: Is session date in [14, 16] (or nearest trading day)?     │
│ 2. First-Half Trend Stretch: |Close(t) - Open(Month)| / ATR_Daily(14) >= 2.5 │
│ 3. Smart-Money Exhaustion: FII Futures L/S >= 0.75 (or <= 0.25)              │
│                            OR Dominant Monthly OI Wall begins unwinding      │
└──────────────────────────────────────┬───────────────────────────────────────┘
                                       │
                  ┌────────────────────┴────────────────────┐
                  ▼                                         ▼
     [ Counter-Trend Signal at Zone ]          [ Late Trend-Continuation ]
     (e.g. Bearish at R1/R2 after rally,       (e.g. Buying R2 breakout on 15th
      or Bullish at S1/S2 after selloff)        after a 2-week non-stop rally)
                  │                                         │
   - Boost Confluence Score: +1              - Penalize Confluence Score: -1
   - Upgrade Target: Unlock 4R-5R Runner     - Flag as "Mid-Month Exhaustion Trap"
     (V-shaped institutional unwinding)        (Skip or require strict short-covering)
```

Do **not** blindly reverse on the 15th; use a **3-Factor Mid-Month Reversal Gate**:
- **Condition 1 — First-Half Trend Extension:** Measure the 10-trading-day directional displacement from the 1st of the month to day $t \in [14, 16]$:
  $$\text{Stretch}_{1\to 15} = \frac{C_{t} - O_{\text{month}}}{\text{ATR}_{\text{Daily}, 14}}$$
  Require $|\text{Stretch}_{1\to 15}| \ge 2.5$ (market is genuinely overextended in one direction into mid-month).
- **Condition 2 — Institutional Positioning Extreme:** FII Index Futures Long-Short Ratio is $\ge 0.75$ (crowded long → look for bearish reversal at $R_1/R_2$) or $\le 0.25$ (crowded short → look for bullish reversal at $S_1/S_2$), OR monthly OI Wall unwinding ($\Delta\text{OI} < 0$) begins at the dominant trend strike.
- **Condition 3 — Price-Action Trigger on the Level Map:**
  - When $t \in [14, 16]$ (adjusted to nearest trading day if the 15th is a weekend/holiday) and Conditions 1 & 2 hold:
  - **Boost Confluence Score (+1)** for **counter-trend Reversal setups at $R_2 / R_1$** (after an up-trend from the 1st) or **$S_1 / S_2$** (after a down-trend from the 1st), and **for Role-Reversal Breakouts** in the new reversed direction.
  - **Unlock Extended $4R\text{--}5R$ Runner Targets** on the counter-trend reversal leg, because mid-month institutional unwinding drives multi-session V-shaped reversals rather than small mean-reverting bounces.
  - **Penalize (-1 score) late trend-continuation breakouts** at $R_2$ (after a 2-week rally) or $S_2$ (after a 2-week selloff) during the 14th–16th window to avoid buying the exact top or selling the exact bottom of the monthly cycle.

---

## 5. Recommended fusion model (Elephant Edge + options & cycle stack)

```
                      [ Bar Completes at Zone S1/S2 or R1/R2 ]
                                      │
          Is it an Elephant / Trigger Bar? (Body >= 50-60%, Range > 1.5x ATR)
                                      │
                         ┌────────────┴────────────┐
                         ▼                         ▼
                        YES                        NO
                         │                         │
            Does Volume / CVD confirm?       Skip / Inactive
           (Vol >= 1.5x Avg, |CVD| >= 65%)
                         │
                         ▼
        Check Institutional Option Chain & Cycle Behavior:
                         │
       ┌─────────────────┴─────────────────┐
       ▼                                   ▼
 [ Breakout Scenario ]             [ Rejection / Reversal Scenario ]
 (Price crosses Zone Edge          (Price wicks into Zone +
  + Plus-Two Bar Confirmation)      Score >= 3 Confluence)
       │                                   │
 Is Delta-OI Unwinding (< 0)?      Is Delta-OI Accumulating (> 0)
 & Not Late Mid-Month Exhaustion?  OR Active Mid-Month (15th ± 1d) Reversal?
       │                                   │
       ├─► YES: Smart Money Squeeze        ├─► YES: Institutional Wall Defended
       │   - Enter Breakout                │   - Enter Zone Reversal
       │   - SL: Opposite Edge of Zone     │   - SL: Outer Edge of Zone + Buffer
       │   - Target: 3R Partial -> 4R-5R   │   - Target: 3R (or 4R-5R on 15th ± 1d)
       │                                   │
       └─► NO: Bull / Bear Trap Setup      └─► NO: Absorption Failure
           - Do NOT chase breakout             - Stand aside
```

A **confluence-scoring** system rather than "indicator on top of indicator":

1. **Base map:** Elephant zones ($S_1, S_2, R_1, R_2$ from §2 Module 1) anchored on the session open / first 1-min candle close (09:16 IST) and snapped to nearest strike walls where applicable.
2. **Overlay levels:** top-2 CE OI strikes (resistance), top-2 PE OI strikes (support), PDH/PDL, gamma flip level, max pain (on expiry), and Order Blocks.
3. **Score each level (0–4, clamped):**
   - +1 if an Elephant zone aligns with an OI wall, gamma wall, PDH/PDL, or Order Block (cluster).
   - +1 if that wall matches the required $\Delta\text{OI}$ dynamic (*building* $\Delta\text{OI} > 0$ for reversal trades; *unwinding / short-covering* $\Delta\text{OI} < 0$ for breakout trades).
   - +1 if Local Range PCR / IV skew supports the direction of the trade at that level.
   - +1 if the dealer-gamma regime (or the **15th $\pm$ 1 day Mid-Month Reversal Gate** when first-half stretch $\ge 2.5\times\text{ATR}_{\text{D}}$) agrees with the planned play.
   - -1 penalty on late trend-exhaustion breakouts during the 14th–16th mid-month reversal window after a sustained 2-week directional stretch.
4. **Trigger:** require a clean price-action confirmation at the level (Elephant marubozu / hammer / engulfing + volume spike $\ge 1.5\times$ + optional Plus-Two candle confirmation), not a bare touch. Take **first-touch** reactions at high-scoring levels; treat repeated touches as weakening.
5. **Risk & Asymmetric Targets ($3R / 4R / 5R$):** stop beyond the level *cluster* ± buffer ($1R$); book partial profit at **$3R$** (or next major confluence zone) and trail SL to breakeven; hold runner for **$4R\text{--}5R$** in short-gamma / short-covering regimes or confirmed **mid-month (15th $\pm$ 1 day) cycle reversals**; enforce the **6-candle time-stop** if price stagnates; sanity-check $R$-targets against the IV-implied expected move.
6. **Discipline:** entry time window (09:20–14:30 IST), Avoid/Chop Mid-Zone filter, max trades/day, mandatory square-off before close (15:10 IST).

**Concrete Smart-Money Execution Matrix:**

```
+---------------------------------------------------------------------------------------------------+
|                                  SMART MONEY VERIFICATION MATRIX                                  |
+-----------------------------------+-----------------------------------+---------------------------+
| Signal at Zone                    | Option Chain & Cycle Telemetry    | Actionable Execution      |
+-----------------------------------+-----------------------------------+---------------------------+
| Bullish Rejection at S1 (Demand)  | Put OI expanding (Delta-Put > 0)  | CONFIRMED LONG REVERSAL   |
|                                   | Local PCR > 1.0, GEX > 0          | Target: 3R (R1 / Mid)     |
+-----------------------------------+-----------------------------------+---------------------------+
| Mid-Month (15th ± 1d) Reversal    | Date in [14, 16], Stretch >= 2.5x | HIGH-CONVICTION REVERSAL  |
| at S1/S2 or R1/R2                 | FII L/S extreme or OI unwinding   | Target: 3R -> 4R-5R Runner|
+-----------------------------------+-----------------------------------+---------------------------+
| Bullish Bar at S1 (Demand)        | Put OI unwinding (Delta-Put < 0)  | DO NOT BUY (False Floor)  |
|                                   | Local PCR < 0.70                  | Skip / Stand Aside        |
+-----------------------------------+-----------------------------------+---------------------------+
| Breakout above R1 (Supply)        | Call OI unwinding (Delta-Call < 0)| CONFIRMED BREAKOUT LONG   |
| (+ Plus-Two Confirmation)         | GEX < 0 (Short-Gamma Squeeze)     | Target: 3R -> 4R-5R Runner|
+-----------------------------------+-----------------------------------+---------------------------+
| Breakout above R1 (Supply)        | Call OI expanding (Delta-Call > 0)| DO NOT BUY BREAKOUT       |
|                                   | OR late rally into 15th ± 1d      | (Bull Trap; Fade on Reject|
+-----------------------------------+-----------------------------------+---------------------------+
| Stagnation after Entry (6 Bars)   | Price within ±0.5R after 6 bars   | EXECUTE 6-CANDLE TIME STOP|
|                                   | GEX heavily positive (Pinning)    | Exit at Market / Breakeven|
+-----------------------------------+-----------------------------------+---------------------------+
```

---

## 6. End-to-End Platform Architecture & Reference Implementation

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ 1. DATA & MARKET INGESTION (tantra-market & tantra-data)                    │
│    - 1-min & 5-min OHLCV Bar stream + NseTradingCalendar (mid-month window) │
│    - NSE Live Option Chain & Lakehouse (Strikes, OI, Delta-OI, GEX, FII)    │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 2. DOMAIN & INDICATOR ENGINE (tantra-core & tantra-market-indicators)       │
│    - LevelMap, SmartMoneyZone, GammaExposure, OrderBlock, StopProtection    │
│    - ElephantZones (Percentiles + 1.618x/2.618x 1-min Anchor + OI Snapping) │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 3. STRATEGY & RISK ENGINE (tantra-strategies, tantra-risk, tantra-exec/oms) │
│    - ElephantEdgeStrategy: 0-4 Confluence Score + Mid-Month 15th ± 1d Gate  │
│    - Plus-Two Rule, 6-Candle Time-Stop, 3R Partial / 4R-5R Runner Brackets  │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ WebSocket / REST / WASM FFI
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 4. PRESENTATION & AGENT LAYER (tantra-ui, tantra-ui-charts, tantra-agent)   │
│    - Level-Map Canvas (Shaded R1/R2 & S1/S2 bands, SL/TSL/3R/5R lines)      │
│    - Regime & Mid-Month Reversal Badge + ReadOnly level_map/oi_walls tools  │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Reference Pine Script v5 Architecture (1-Min Anchor + R1/R2/S1/S2 Zones + 3R/5R Projections)

For parity verification against TradingView charts, the following Pine Script v5 reference captures the 1-minute opening anchor, 2 resistance / 2 support zones, and 3R / 5R target lines.

> **Non-normative (2026-12-25).** This sketch is the in-repo Method 1B hypothesis, not a vendor formula. It also has two known defects. (1) `ta.atr(14)` is called inside a conditional block, so its series is not updated on every bar (Pine warns about this); compute it unconditionally. (2) On a 5-minute chart it latches the first 5-minute bar, not the 09:15 1-minute bar; use `request.security_lower_tf` or a 1-minute chart. §12.2.2 is the normative definition.

```pinescript
//@version=5
indicator("Elephant Edge Strategy Engine (Reference)", overlay=true, max_boxes_count=500, max_labels_count=500)

// --- INPUTS ---
grp_setup   = "Elephant Edge Anchor Settings"
mult_r1     = input.float(1.618, title="R1/S1 Multiplier", group=grp_setup)
mult_r2     = input.float(2.618, title="R2/S2 Multiplier", group=grp_setup)
zone_ratio  = input.float(0.382, title="Zone Thickness Ratio", group=grp_setup)

grp_targets = "Risk & Target Multipliers"
risk_rr3    = input.float(3.0, title="Target 1 (3R Multiple)", group=grp_targets)
risk_rr5    = input.float(5.0, title="Target 2 (5R Multiple)", group=grp_targets)

// --- SESSION & 1-MIN ANCHOR LATCH ---
var float day_open_close = na
var float day_anchor_rng = na
var bool  first_bar_done = false

is_new_day = ta.change(time("D")) != 0

if is_new_day
    first_bar_done := false
    day_open_close := na
    day_anchor_rng := na

if not first_bar_done
    day_open_close := close
    day_anchor_rng := math.max(high - low, ta.atr(14))
    first_bar_done := true

// --- ZONE CALCULATIONS ---
zone_buf  = day_anchor_rng * zone_ratio
r1_center = day_open_close + (day_anchor_rng * mult_r1)
r2_center = day_open_close + (day_anchor_rng * mult_r2)
s1_center = day_open_close - (day_anchor_rng * mult_r1)
s2_center = day_open_close - (day_anchor_rng * mult_r2)

// --- ASYMMETRIC R-MULTIPLE PROJECTIONS ---
risk_unit = math.abs((r1_center - zone_buf) - day_open_close)
bull_3r   = day_open_close + (risk_unit * risk_rr3)
bull_5r   = day_open_close + (risk_unit * risk_rr5)
bear_3r   = day_open_close - (risk_unit * risk_rr3)
bear_5r   = day_open_close - (risk_unit * risk_rr5)

plot(bull_3r, title="Bull 3R Target", color=color.purple, style=plot.style_circles)
plot(bull_5r, title="Bull 5R Target", color=color.blue,   style=plot.style_circles)
plot(bear_3r, title="Bear 3R Target", color=color.purple, style=plot.style_circles)
plot(bear_5r, title="Bear 5R Target", color=color.blue,   style=plot.style_circles)
```

---

## 7. Data sources & practical notes for systematic implementation

- **NSE public option chain** (strike-wise OI, ΔOI, volume, IV, LTP) — snapshot every 3–5 minutes intraday; official file at EOD. This is sufficient to compute OI walls, ΔOI matrix, Local PCR, max pain, and per-strike GEX (Black-76 gamma × OI × lot size × spot scaling).
- **India VIX**, **FII/DII/Pro index futures & options OI** (NSE public participant-wise OI files — already scoped in `tantra-data` gap 0013), **GIFT Nifty** for the early read.
- **Trading Calendar & Mid-Month Window:** `mid_month_window` (dates 14–16, shifted to the nearest trading session via `NseTradingCalendar` when the 15th falls on a weekend/holiday) combined with rolling 10-day daily ATR stretch.
- **Freshness rule:** OI levels move intraday — recompute the overlay every 5–15 minutes; never trade an overnight OI wall as if it were current.
- **Expiry rollover:** the nearest weekly expiry changes each week, and the chain and its walls shift with it, so use the *correct* expiry and watch the roll. Corrected 2026-12-25: since the SEBI F&O measures of Nov 2024, each exchange keeps one weekly index contract (NSE: Nifty 50; Bank Nifty weeklies were discontinued). Since 1 Sep 2025, NSE weekly and monthly expiries fall on **Tuesday**. Read expiry dates from the instrument master / bhavcopy `XpryDt`; never hard-code a weekday.
- **Validation discipline:** percentile-lookback windows and exact defaults of commercial scripts are not public — the only way to trust any variant is to backtest it on your own data (golden-vector parity, in the Tantra sense) before going live. Cost, slippage, and STT matter a lot at intraday scale.

---

## 8. Honest assessment & caveats

- **Proprietary sources:** commercial scripts (AlgoBing, Elephant Club invite-only scripts) are closed-source. Everything above is reconstructed from public documentation, trading rules, and open community implementations.
- **What likely carries the real edge** (independently testable): (1) volatility-adaptive levels anchored on the 09:16 post-open equilibrium instead of fixed static pivots, (2) confluence + strike-snapping between price-derived levels and live option-chain OI walls, (3) $\Delta\text{OI}$ short-covering vs writing differentiation to separate $4R\text{--}5R$ squeezes from bull/bear traps, (4) mid-month (15th $\pm$ 1 day) institutional cycle awareness gated by actual 2-week trend stretch and FII positioning extremes (never traded as a blind calendar date), and (5) strict risk/time discipline (Plus-Two rule, 6-candle time-stop, mandatory SL).
- **GEX caveats:** estimate, not fact; dealer-side assumption differs across vendors; intraday OI is provisional. Use GEX for regime classification and wall ranking, not as a point-level price target.
- **Not a recommendation:** this is a research synthesis for building/testing a systematic intraday strategy, not investment advice.

---

## Appendix — Quick level-map checklist for a session

1. **Pre-open Calendar & Cycle Check:** Is today within the **15th $\pm$ 1 day mid-month window**? If yes, compute the month-to-date directional stretch ($\text{Stretch}_{1\to 15}$) and check FII Index Futures Long-Short Ratio for exhaustion extremes.
2. **09:15–09:16:** Let the first 1-min candle close → record session open, $C_{1\text{min}}$, and first-candle high-low range.
3. **Compute Elephant zones ($S_1, S_2, R_1, R_2$)** from the opening anchor.
4. **Pull the option chain (nearest weekly expiry):** top-2 CE OI above spot, top-2 PE OI below spot; snap adjacent Elephant zones to strike walls; note $\Delta\text{OI}$ sign, Local PCR, max pain, and gamma regime & flip.
5. **Mark PDH / PDL / previous close** and active Order Blocks on the chart.
6. **Cluster-map:** mark all levels that coincide; score 0–4 (applying the mid-month reversal boost/penalty if inside the 14th–16th window).
7. **Execute:** Trade only at score ≥ 3 levels with a clean reaction candle + volume (+ Plus-Two confirmation on breakouts), first-touch preference, inside the entry window (09:20–14:30).
8. **Manage Risk:** Anchor SL beyond the zone cluster ($1R$); book partial at $3R$, trail runner for $4R\text{--}5R$ on short-gamma/squeeze or confirmed mid-month reversal setups; exit after 6 stagnant candles; square off by 15:10 IST.

---

## 9. 2026-12-24 Empirical Audit & v4 Upgrade Findings

An empirical audit and real NSE lakehouse ablation (`NIFTYBEES` 5m: 4,495 bars Aug–Nov 2026; 7 NSE 1D equities: 1,679 bars each, Jan 2020–Oct 2026, net of spread & statutory costs) identified why the earlier v3 percentile-band implementation stalled around Sharpe `<= 0.55`:

1. **Lineage & Zone-Model Mismatch:** Earlier v3 relied on AlgoBing-style static session-open percentile bands (`25/35` support vs `63/74` resistance applied to one-sided excursions `(open - low)` / `(high - open)`), causing `S1` to be breached on ~75% of sessions. *2026-12-25 correction:* that breach rate follows from the one-sided-excursion reading itself, which is very likely a misreading of the vendor text (§12.2.1, §12.8.2). It is not evidence against percentile levels. Also, "Elephant Club's actual core is Base + Explosive Supply/Demand footprints" is **not supported by any public source**. It is this project's own model, which backtested better (**Base + Explosive institutional Supply/Demand footprints** paired with **first-touch revisits** and **exact Plus-2 breakouts**, `bar[t+1..t+2]` breaking the breakout bar's high/low).
2. **Resolved Code & Math Defects:**
   - **Rust study-loop pipeline (`tantra-market-compute/src/finance/studies/pipeline/`):** Added `IndicatorSpec::Adx`, `ElephantFootprintExtractor` (Base 1–3 bars + `1.35× ATR` displacement + FVG + mitigation end-index + 4S/4R cap), `ElephantFootprintSignalFilter` (first-touch consumption, EMA(20)/EMA(50)/ADX/RSI regime gating, exact Plus-2 breakout trigger, `>= 1.35×` opposing-zone R:R filter), doji-filtering in `RejectionWickFilter`, non-overlapping single-position simulation + directional stagnation/trailing in `OuterBufferStopPolicy`, true **annualized daily-equity Sharpe** (`mean_daily / std_daily × √252`), and live option-chain OI wall snapping in `StrategyLoopKernel`.
   - **Python strategy (`tantra-strategies`):** Added `ElephantFootprintExtractor` (`sdk/primitives.py`) and updated `ElephantEdgeStrategy` (`strategies/elephant_edge.py`) with 20-session rolling cap, optional symmetric percentiles, EMA(20)/EMA(50)/RSI trend gating, exact Plus-2 extreme breakouts, opposing-zone R:R filtering, weighted `OI × Gamma` GEX/flip/walls, consistent ΔOI scoring, true MTD mid-month stretch tracking, and signed excursion in 6-bar stagnation and trailing stop activation.
   - **Runtime wiring (`tantra-runtime`):** Updated `build_strategy_pipeline` and `RuntimeStrategyRunner` to use `ElephantFootprintExtractor` + `ElephantFootprintSignalFilter`, intraday minute-bar loading (`timeframe_minutes`), and non-overlapping `OuterBufferStopPolicy`.
3. **Observed Lakehouse Ablation (Net of NSE Costs):**
   - `NIFTYBEES 5m` (4,495 bars): Legacy `ZoneTouch` (`n=1,515`, `-0.049R`, PF `0.87`, Sharpe `-2.42`, MaxDD `81.51R`) & `RejectionWick` (`n=428`, `-0.070R`, PF `0.82`, Sharpe `-2.28`, MaxDD `32.58R`) → **V4 Footprint + Plus-2 + EMA50 Gate (`n=61`, `42.62%` WR, `+0.072R`, PF `1.16`, Annualized Sharpe `+0.96`, MaxDD `5.10R`)**.
   - `1D` NSE Equities (2020–2026): `INFY` (`+0.344R`, PF `1.80`, Sharpe `0.49`, MaxDD `4.23R`; Revisit-only `+0.493R`, PF `2.14`), `ICICIBANK` (`+0.158R`, PF `1.39`, MaxDD `5.06R`), `RELIANCE` (Revisit-only P&T `+0.264R`, PF `1.57`, Sharpe `0.42`, MaxDD `5.00R`), `SBIN` (`+0.081R`, PF `1.17`, MaxDD `6.09R`), `TCS` (`+0.069R`, PF `1.14`, MaxDD `3.99R`).

---

## 10. 2026-12-24 Multi-Instrument F&O Equities & Causal Past Option-Chain Backtest

Evaluated across **8 options-enabled NSE equities** (`RELIANCE`, `HDFCBANK`, `ICICIBANK`, `INFY`, `TCS`, `SBIN`, `BAJFINANCE`, `AXISBANK`) over 58 calendar days of `5m`/`15m` bars (+ 7d `1m` anchors) paired with **45 trading days of real NSE UDiFF F&O Bhavcopy option chains** (`2026-10-19` to `2026-12-23`, strict `as_of_date < session_date` causal lookup, net of `4 bps` spread + Indian statutory costs):

1. **Causal Past Option-Chain Integration (`tantra-market-compute` & `tantra-strategies`):**
   - Added `DatedOptionChainSnapshot`, `SessionOptionContext`, and `OptionChainFilterConfig` (`LoopEvalRequest::option_chain_history`), plus `open_interest_change` / `gamma` on `LiveOptionStrikeQuote` (`options_events.rs`, `pipeline/types.rs`, `pipeline/zones.rs`, `pipeline/signals.rs`, `pipeline/kernel.rs`).
   - Added `SimulatedContext.seed_options_history` (`tantra-strategies/sdk/context.py`) with causal `as_of <= bar.ts` lookup.
   - `ZoneExtractor::extract_with_options` snaps `ElephantClub1m` / `ElephantZones` bands to top-2 Put/Call OI walls (`<= 1 * strike_step`) and emits `OI_CE_1`, `OI_PE_1`, and `MaxPain` levels; `ElephantFootprintSignalFilter::detect_signals_with_options` blocks breakouts into defending OI writing walls (`ΔOI >= 0` within `min_opposing_rr * 1R`), allows short-covering squeezes (`ΔOI < 0`), and filters revisits where nearby Put/Call writers are unwinding or local PCR contradicts direction.
2. **Observed Portfolio Ablation (`5m`, 8 F&O Equities, Net of Costs):**
   - Legacy `Zones+Touch` (`1,267` trades, `-0.2478R`, PF `0.53`, Sharpe `-6.27`, MaxDD `58.14R`) & `Zones+Wick` (`773` trades, `-0.2047R`, PF `0.57`, Sharpe `-4.56`).
   - Baseline `FootprintV4` (`PartialAndTrail 1.5R/4R`): No OC (`253` trades, `45.8%` WR, `+0.0764R`, PF `1.23`, Sharpe `0.63`, IS `+0.096R` / OOS `-0.016R`) → **Past OC** (`178` trades, `47.8%` WR, `+0.1236R`, PF `1.39`, Sharpe `1.01`, MaxDD `9.28R`, IS `+0.099R` / OOS `+0.091R`).
   - **Optimized `5m` Config (`disp=1.35×ATR`, `sl_buffer=0.50×ATR`, `min_opposing_rr=1.35`, `adx_min=22`, Revisit-only `p2=false`, `OuterSL_3R`, `horizon=24`):**
     - Without OC: `200` trades, `50.0%` WR, `+0.2122R` (`+42.44R`), PF `1.49`, Sharpe `1.50`, MaxDD `11.36R`, IS `+0.237R` / OOS `+0.258R`.
     - **With Past OC (`oc=true`)**: `127` trades, `54.3%` WR, **`+0.3725R`** (`+47.31R`), **PF `1.90`**, **Sharpe `1.99`**, **MaxDD `7.78R`**, IS `+0.343R` / OOS `+0.701R`.
     - Top individual equities (`5m` Past OC): `SBIN` (`+1.063R`, `73.3%` WR, PF `4.37`, Sharpe `4.73`), `RELIANCE` (`+0.560R`, `64.3%` WR, PF `2.44`, Sharpe `3.81`), `AXISBANK` (`+0.497R`, `56.5%` WR, PF `1.97`, Sharpe `3.33`), `BAJFINANCE` (`+0.286R`, PF `1.51`, Sharpe `1.88`), `HDFCBANK` (`+0.301R`, PF `1.55`, Sharpe `1.07`), `TCS` (`+0.233R`, PF `1.36`, Sharpe `0.93`).

---

## 11. 2026-12-24 Strategy Builder Unification & EE-Club-v2.0 Reconstruction

1. **Unified Strategy Builder & Non-F&O Support (`tantra-runtime` & `tantra-ui-web`):**
   - Added selectable filter & chain parameters to `StrategyLoopRequest` (`enable_plus_two_breakouts`, `trend_adx_min` `0..=60`, `min_opposing_rr` `0..=10`, `use_option_chain`), regenerating `schema/openapi.v2.json` and `src/lib/api-schema.d.ts` (contract verified across `tantra-agent-mcp` & `tantra-ui-web`).
   - Added `load_historical_chain_snapshots` in `tantra-runtime-server`: returns empty `Vec` gracefully when an instrument has no option-chain history, allowing cash equities, ETFs, commodities, and forex to run `ElephantFootprintExtractor` / `ElephantClub1m` cleanly (verified via `elephant_edge_v4_works_on_instruments_without_option_chain`).
   - Exposed all Elephant Edge / Club modes (`elephant_edge_v4`, `elephant_club_pdhl`, `elephant_club_ore`, `elephant_club_percentile`, `elephant_edge_v3_zones`), `1m` timeframe support, Plus-2/ADX/R:R/`use_option_chain` parameters, non-F&O fallback notice, and `Stop Px`/`Target Px` columns under one `elephant_edge` Strategy Builder entry.
2. **Modular EE-Club-v2.0 Reconstruction & Pine v5 Suite (`tantra_strategies/ee_club_v2/`):**
   - Implemented the 8-module confirmed-bar `Decimal`-only engine: M1 `ee2_context.py` (IST `09:15–15:30`, `09:16` anchor `O`, daily `LOW`/`NORM`/`HIGH` volatility regime), M2 `ee2_zones.py` (causal trailing `N=120` per-minute percentile bands, `round(O,50)` strikes, PD OHLC), M3 `ee2_midline.py` (5 selectable Blue Line variants `A–E`), M4 `ee2_validate.py` (`engulfing`/`wick`/`body`/`any` + volume + momentum), M5 `ee2_bias.py` (`BULL`/`BEAR`/`NEUT` + confidence), M6 `ee2_signals.py` (`S1–S5`, `S5` off by default, `F1–F9` gates + optional `F10` first-candle in-zone bias toggle, conflict suppression, precedence, partial/trail/time/session-close FSM), M7 `ee2_risk.py`, and M8 `ee2_alerts.py`.
   - Added reproducible `120/20` walk-forward + sensitivity grid + bootstrap 95% CI + Deflated Sharpe harness (`ee2_backtest.py`), non-repainting Pine Script v5 strategy (`ee_club_v2.pine`), methodology & ambiguity register (`docs/METHODOLOGY.md`), `README.md`, and `15/15` unit/truth-table tests (`pytest -v tests/strategies/test_ee_club_v2.py`).

---

## 12. Implementation specification (normative, 2026-12-25)

This section is the build contract. It is organised around the four outputs the project brief asks for, in this order:

1. **Direction**: a per-session and per-confirmed-bar bias, `BULL` / `BEAR` / `NEUTRAL`, with a confidence (§12.3).
2. **Buy/sell signals**: an entry state machine gated by direction, with stops and targets (§12.4, §12.7).
3. **Smart-money / operator entry detection**: explicit detectors that emit typed events (§12.5).
4. **Stop-hunt (SL-sweep) avoidance**: a sweep detector, sweep-and-reclaim entries, hunt-resistant stop placement, and backtest measurement (§12.6).

Each output can be built and tested on its own. All four sit on a shared **level layer** (§12.2). A sibling spec, `docs/research/mammoth-footprint-strategy.md`, uses the same vocabulary (zone lifecycle `FRESH/TESTED/BROKEN_FLIPPED/EXHAUSTED`, candle grammar `PAT_DOJI/PINBAR/ENGULFING/SLASH`, `SweepShield`, `post_sweep_reclaim`, `min_sep`). This section reuses those names and states where the defaults differ.

### 12.0 Scope, data flow, conventions, errata

#### 12.0.1 Models and profiles

| Profile id | What it reproduces | Level maps used | Entry setups enabled | Status |
| :--- | :--- | :--- | :--- | :--- |
| `ab_parity` | AlgoBing Elephant Edge (indicator + vendor-blog strategy) | §12.2.1 AlgoBing map, §12.2.3 PD OHLC, strikes, daily pivot | `E5` only | formula partly recovered (H1 default) |
| `club_parity` | Elephant Club Elephant Edge V1 as described by the brief | §12.2.2 Club 1m map, Blue Line | `E1`, `E2` (zones only) | formula **unknown**; pluggable until fitted |
| `fused` (default) | This project's model: both maps + footprints + detectors + direction + FSM | all of §12.2 | `E1`–`E4` (`E5` optional) | project design |

The fused model is distinct from both vendors. Neither vendor publishes smart-money detectors, a direction engine or sweep-aware stops. Those parts are this project's design and are labelled as such in the evidence table (§12.10).

#### 12.0.2 Data flow

```
 bars (1m anchor slice + execution TF + daily)   optional: futures OI bars, option-chain snapshots, delivery stats
          │                                                   │
          ▼                                                   ▼
 [12.2 Level layer] ──levels/zones──►  [12.5 Smart-money detectors F1–F9] ──SmartMoneyEvent──┐
          │                            [12.6.1–2 Liquidity map + sweep detector] ──Sweep/Break──┤
          │                                                                                     ▼
          └──────────────────────────────────────────────────────────────►  [12.3 DirectionEngine] ──DirectionSnapshot──┐
                                                                                                                       ▼
                                                     [12.4 Signal FSM E1–E5] ◄── events, levels, bias ─────────────────┘
                                                                 │
                                                                 ▼
                                         [12.6.3 Stop placement + 12.7 risk/exit manager (SweepShield)]
                                                                 │
                                                                 ▼
                     EntrySignal / TradeRecord / KPIs (+12.6.5 stop-hunt metrics)
```

How (3) and (4) feed (1) and (2):
- Direction component `D7` uses the latest valid smart-money or sweep event.
- `D8` uses the derivatives detectors `F6` and `F7`.
- The FSM arms `E1` from `F4` `SweepReclaim`, takes `E2` zones from `F2`, arms `E3` from `F1` displacements, and gates `E2`/`E3` with `F7`.
- Stop placement uses the liquidity map and the sweep extreme from §12.6.

#### 12.0.3 Conventions (apply everywhere)

- **Numbers.** Every price, quantity, ratio, percentage, OI and volume is `Decimal` (Rust `rust_decimal::Decimal`, Python `decimal.Decimal` with 28-digit context). There are no floats anywhere in the domain, including in test oracles. Division happens at full precision. Rounding happens only at emission, through the tick-snapping functions below.
- **Tick snapping.** `tick` comes from the instrument master; never hard-code it (tests use `0.05`). Define `snap_near(x) = round_half_up(x / tick) * tick`, `snap_down(x) = floor(x / tick) * tick` and `snap_up(x) = ceil(x / tick) * tick`. Then:
  - level and zone centres use `snap_near`;
  - zone lows use `snap_down` and zone highs use `snap_up`, so zones only widen;
  - a long stop uses `snap_down` and a short stop uses `snap_up`, so stops move farther away;
  - a long target uses `snap_down` and a short target uses `snap_up`, so targets move nearer;
  - stop-entry prices use `snap_up` for longs and `snap_down` for shorts.
- **Confirmed bar only.** All logic runs at a bar's close. An event dated bar `t` may use data of bars `≤ t` only. The default fill for a market entry is **bar `t+1` open**; `fill = signal_close` exists only for parity with today's Rust simulator. A zone built from bars `≤ i` becomes active at `i+1`. Nothing repaints: once emitted, an event, level or signal is never changed or deleted. A later state change is a new event.
- **Sessions (NSE cash and F&O).** The regular session is 09:15:00–15:30:00 IST and bars are labelled by their start time. The **first 1-minute candle** is the bar starting 09:15:00 and closing 09:16:00: `O1, H1, L1, C1`. The **session open** `O_d` is the open of the first regular-session bar; for NSE equities this equals the pre-open equilibrium price. Session boundaries come from `NseTradingCalendar` / `SessionPreset`.
- **Holidays, half days, special sessions.** Holidays have no session and are not counted in any lookback (windows count trading sessions). Special or shortened sessions (for example Muhurat) use the calendar's open and close. They are excluded from percentile history when their length is under 50% of a normal session, and they carry `short_session = true`.
- **Missing first bar.** If there is no 1-minute bar starting 09:15, use the earliest 1-minute bar starting before 09:20 and set `anchor_quality = Degraded`. If there is none, set `anchor_quality = Missing`, emit no Club map that session and disable components that need the anchor. The AlgoBing map needs only `O_d` from the first execution-timeframe bar.
- **Gaps.** `gap_kind = GapUp` if `O_d > PDH`, `GapDown` if `O_d < PDL`, else `Inside`. Gaps never change a level formula. They feed `D4` and `F5`.
- **Warm-up.** Wilder `ATR(14)` (seed = simple mean of the first 14 true ranges), `EMA(20/50)`, `ADX(14)` and `SMA20(volume)` are "not ready" until their period has passed. A component with a not-ready input contributes 0 and is excluded from the confidence denominator (§12.3). Level maps carry `ready: bool`. Nothing trades off a map with `ready = false`.
- **ATR naming.** `ATR` is ATR(14) on the execution timeframe. `ATR_D` is daily ATR(14) from completed sessions only. `ATR_1m` is ATR(14) on 1-minute bars as of the bar before the anchor.
- **Data tiers.** Every detector declares the minimum tier it needs. The engine must run, in degraded form, at T0.

| Tier | Data | Typical instruments |
| :--- | :--- | :--- |
| T0 | OHLC only (no usable volume) | spot indices |
| T1 | + volume | cash equities, ETFs, futures |
| T2 | + daily delivery stats (`DELIV_QTY`, `DELIV_PER`, EOD) | NSE cash equities |
| T3 | + futures open interest (intraday bars or EOD bhavcopy) | F&O underlyings |
| T4 | + option chain (strike OI, ΔOI, premium; EOD bhavcopy `as_of < session_date`, or intraday snapshots ≤ 15 min old) | F&O underlyings |

#### 12.0.4 Errata applied to §1–§11 in this revision

1. §1 rewritten:
   - AlgoBing = the former "Signal Algo".
   - Its TradingView script is an indicator; the strategy version is described only on the vendor blog.
   - Elephant Club publicly offers Version 1 only, with no formulas.
   - "Elephant Edge V3" is a different vendor (TWD Elite).
   - The Plus-Two rule, 6-candle stop, 3R/4R/5R and mid-month rule are marked as project design, not vendor facts.
2. §2 Method 1A: the anchor is the session open, not the 1-minute close. The 25/35/63/74 values are vendor *examples*. The percentile distribution is unpublished, and the earlier one-sided-excursion reading is shown to be lopsided.
3. §2 Method 1B is labelled an in-repo hypothesis.
4. §2 entry types: the vendor documents "Entry Type 1/2" (breakout/crossover) with stop orders beyond the signal candle, not Breakout/Reversal/Retest.
5. §2 version table is labelled an unverified project taxonomy.
6. §4 Layer H is labelled an unverified hypothesis, and the expiry weekday is fixed: NSE expiries moved to Tuesday from 1 Sep 2025.
7. §6 Pine sketch is marked non-normative, with two defects noted.
8. §7 expiry facts fixed: one weekly index per exchange; NSE expires on Tuesday.
9. §9 "Elephant Club's actual core is footprints" is now marked as this project's model, not a sourced fact.

### 12.1 Inputs and parameters

All parameters are serialisable config. Defaults in **bold**; the allowed range is enforced at construction (typed error, never a silent clamp).

| Group | Parameter | Default | Range | Notes |
| :--- | :--- | :--- | :--- | :--- |
| Timeframes | `exec_tf` | **5m** | 1m, 3m, 5m, 15m | intraday only; daily or higher is an error (vendor behaviour) |
| | `anchor_tf` | **1m** | 1m | needs an auxiliary 1-minute slice when `exec_tf > 1m` |
| | `htf` | **15m** | 15m, 30m, 60m, 1D | for `D6`; pre-session uses 1D |
| Session | `session_open` / `session_close` | **09:15 / 15:30** IST | calendar | |
| | `entry_window` | **09:20–14:30** | inside session | vendor example 09:15–14:30; first 5 minutes blocked by default |
| | `square_off` | **15:15** | 15:00–15:25 | vendor example exit window 15:10–15:30 |
| AlgoBing map | `ab_percentiles` | **25, 35, 63, 74** | each in 1..99, strictly increasing | vendor example values |
| | `ab_model` | **SignedPooled** | SignedPooled, PerSideSymmetric, PerSideAsymmetricLegacy | §12.2.1 |
| | `ab_lookback_sessions` | **20** | 5..250 | |
| | `ab_min_sessions` | **5** | 1..`ab_lookback_sessions` | below this, `ready = false` |
| | `ab_percentile_method` | **NearestRank** | NearestRank, Linear | |
| | `ab_min_box_frac` | **0.05** | 0..0.5 | fraction of the median session range |
| | `ab_session_period` | **Daily** | Daily, Weekly, Monthly | vendor supports all three |
| Club map | `club_anchor` | **Close** | Close, Open, Hl2, Hlc3 | of the first 1-minute bar |
| | `club_scale` | **MaxRangeAtr** | Range1m, MaxRangeAtr, PdhlBlend, Percentile | |
| | `club_k1`, `club_k2` | **1.618, 2.618** | 0 < k1 < k2 ≤ 10 | |
| | `club_kw` | **0.382** | 0..2 | half-width multiple |
| | `club_hw_floor_pct` | **0.001** | 0..0.01 | of `O1` |
| Context | `strike_step` | instrument (Nifty **50**, BankNifty **100**) | > 0 | cash without options: the nice step nearest 0.5% of price |
| | `strike_min_dist` / `strike_max_dist` | **0 / 3×step** | ≥ 0 | vendor "MinZone/MaxZone" |
| | `blue_line` | **Vwap** | Vwap, ZoneMid, RangeMid, Blend(w), VwMedian | ee2 A–E |
| Footprints | `disp_atr_mult` | **1.35** | 1.0..3.0 | |
| | `disp_body_ratio` | **0.55** | 0.3..0.95 | |
| | `base_max_bars` | **3** | 1..5 | |
| | `fp_max_age_bars` | **250** | 20..2000 | |
| Direction | `bias_threshold` | **3** | 1..8 | |
| | `bias_min_frac` | **0.30** | 0..1 | |
| | `flip_confirm_bars` | **2** | 1..5 | |
| | `event_lookback_bars` | **12** | 1..60 | |
| Sweeps | `sweep_reclaim_bars` (K) | **3** | 1..6 | |
| | `pen_min_atr` | **0.05** | 0..0.5 | |
| | `pen_max_atr` | **1.0** | 0.2..3 | |
| | `break_close_atr` | **0.35** | 0.1..1.5 | |
| | `cluster_merge_atr` | **0.15** | 0..0.5 | |
| Stops | `stop_mode` | **SweepShield** | Touch, Close, SweepShield | |
| | `q_sweep_atr` | rolling p90; defaults **1D 0.45 / 15m 0.60 / 5m 0.80 / 1m 0.80** | 0..3 | §12.6.3 |
| | `post_sweep_buffer_atr` | **0.25** | 0..1 | |
| | `probation_max_atr` | **0.35** | 0..1 | |
| | `hard_extra_atr` | **0.50** | 0.1..3 | |
| | `max_r_atr` | **2.0** | 0.5..5 | |
| Risk | `targets_r` | **3, 4, 5** | strictly increasing, > 0 | |
| | `partials` | **50%, 25%, 25%** | sums to 100% | |
| | `trail_atr` | **2.0** | 0.5..5 | |
| | `time_stop_bars` | **6** | 0 (off)..60 | |
| | `time_stop_min_mfe_r` | **0.5** | 0..3 | |
| | `min_opposing_rr` | **1.35** | 0..10 | |
| | `max_trades_day` | **3** | 1..20 | |
| | `max_losses_day` | **2** | 1..20 | |
| | `risk_per_trade_pct` | **0.75%** | 0.05..5% | |
| Option chain | `use_option_chain` | **true if T4** | bool | |
| | `oc_snap_max_steps` | **1** | 0..3 | |
| | `oc_max_age_min` | **15** (intraday) | 1..60 | EOD snapshots must have `as_of < session_date` |

### 12.2 Level layer

#### 12.2.1 AlgoBing percentile map (`EE-AB`)

**Public facts** (sources AB1–AB3 in §12.12):
- "Previous sessions' intraday range behaviour" yields "percentile distances" that are "projected symmetrically above and below the current session open".
- "Lower percentile zones → potential support; upper percentile zones → potential resistance".
- Levels are session-fixed and recomputed every session; there are "four dynamic S/R levels plotted for each session".
- Inputs are "Level 1, 2, 3, 4 … e.g. 25/35 and 63/74".
- Zones are drawn as coloured boxes.

**Default model H1 = `SignedPooled`.** All four percentiles are read from one *signed* distribution of open-relative excursions. 25↔74 and 35↔63 are then near-mirror quantiles (100−74 = 26, 100−63 = 37), which is the most economical reading of all the quoted phrases at once. On 58,320 NSE symbol-sessions it gives symmetric touch rates (§12.8.2). This is *inferred*, not confirmed; §12.10 lists the observation that would settle it.

```
inputs : completed sessions s in window W (last ab_lookback_sessions trading sessions of period ab_session_period,
         excluding short sessions), each with O_s, H_s, L_s; current session open O_d; tick
U_s  = max(0, H_s - O_s)                      # upside excursion
Dn_s = max(0, O_s - L_s)                      # downside excursion
X    = [ U_s for s in W ] ++ [ -Dn_s for s in W ]      # len(X) = 2*|W|; zeros are kept as 0
q(p) = NearestRank(X, p)  where rank = ceil(p * len(X) / 100), clamped to [1, len(X)], 1-based on ascending X
       (Linear: Decimal linear interpolation at position (p/100)*(len-1); only when ab_percentile_method = Linear)
(p1, p2, p3, p4) = ab_percentiles                # default 25, 35, 63, 74
L1 = O_d + q(p1)   # outer support   (label S2_line)
L2 = O_d + q(p2)   # inner support   (label S1_line)
L3 = O_d + q(p3)   # inner resistance(label R1_line)
L4 = O_d + q(p4)   # outer resistance(label R2_line)
# open-side sanity (needed when many Dn_s = 0 or many U_s = 0):
if L2 >= O_d: L2 = O_d - tick ;  L1 = min(L1, L2 - tick)
if L3 <= O_d: L3 = O_d + tick ;  L4 = max(L4, L3 + tick)
min_w = max(2*tick, ab_min_box_frac * median([H_s - L_s for s in W]))
SupBox = [L1, L2] ; ResBox = [L3, L4]
for box in (SupBox, ResBox):
    if box.high - box.low < min_w:              # expand about midpoint
        m = (box.low + box.high) / 2 ; box = [m - min_w/2, m + min_w/2]
    box = [snap_down(box.low), snap_up(box.high)]
lines: L1..L4 = snap_near(...)
ready = (|W| >= ab_min_sessions)
```

- Emitted once per session at `O_d`; the map is session-fixed. It is usable from the close of the first bar (a first-bar touch counts) because it depends only on `O_d`.
- **Variants** (selectable, for fitting and back-compat):
  - `PerSideSymmetric` (H2, LuxAlgo-style): `U_k = O_d + NearestRank(U, p_k)`, `D_k = O_d − NearestRank(Dn, p_k)` for each `p_k`, giving 4 upper + 4 lower lines.
  - `PerSideAsymmetricLegacy` (H3, today's repo): `S1 = O_d − P25(Dn)`, `S2 = O_d − P35(Dn)`, `R1 = O_d + P63(U)`, `R2 = O_d + P74(U)`.
- **Differences from the current code** (`ElephantZonesExtractor`, `zones.rs:135`; Python `primitives.py:194`):
  - The anchor must be `O_d`, not the `0.5·C1 + 0.5·prev_pivot` "equilibrium".
  - There are no ATR floors on the distances (`max(d, 0.5·ATR)`, `max(d, ATR)`).
  - Boxes come from the percentiles, not from an ATR half-width.
  - Tick snapping replaces `round_dp(2)`.

#### 12.2.2 Elephant Club 1-minute map (`EE-EC`)

**Public facts:** zones serve as entry/stop/target; there is a green zone, a "second zone" and a blue line. **Project brief:** two supports and two resistances are anchored on the 09:15–09:16 1-minute candle close. **The formula is not public.** Implement it as a **parametric model** so that fitter output (§12.10.3) plugs in without code changes. The default equals today's `ElephantClub1mMode::Ore1m`, plus the non-overlap and snapping rules this spec adds.

```
inputs : first 1m bar (O1,H1,L1,C1) per §12.0.3; ATR_1m (ATR14 on 1m bars up to the bar before 09:15, may span prior sessions); tick
A  = anchor(club_anchor)  : Close → C1 | Open → O1 | Hl2 → (H1+L1)/2 | Hlc3 → (H1+L1+C1)/3
Rg = scale(club_scale)    : Range1m → max(H1-L1, tick)
                            MaxRangeAtr → max(H1-L1, ATR_1m)                     (default)
                            PdhlBlend → max(0.5*(PDH-PDL) + 0.5*(H1-L1), ATR_1m)   (= Pdhl1m; use k1=0.382,k2=0.618)
                            Percentile → use §12.2.1 with O_d := A                 (= Percentile1m, model per ab_model)
cR1 = snap_near(A + k1*Rg) ; cR2 = snap_near(A + k2*Rg) ; cS1 = snap_near(A - k1*Rg) ; cS2 = snap_near(A - k2*Rg)
hw0 = max(kw*Rg, 0.25*ATR_1m, club_hw_floor_pct*O1)
min_sep = 2*tick
hw  = min(hw0, (min(cR2-cR1, cS1-cS2) - min_sep)/2, (cR1 - A) - min_sep, (A - cS1) - min_sep)   # non-overlap, A stays outside bands
require hw >= tick else ready=false
band(c) = [snap_down(c - hw), snap_up(c + hw)]
R1=band(cR1) R2=band(cR2) S1=band(cS1) S2=band(cS2) ; active from the first exec-TF bar that starts at or after 09:16
```

Invariant: `S2.high < S1.low`, `S1.high < A < R1.low` and `R1.high < R2.low`, each gap ≥ `min_sep`. The current `Ore1m` code can produce overlapping R1/R2 bands (TV-2).

Alternative model `ClubPctEnvelope` (today's `ee_club_v2.ee2_zones`): a causal trailing per-minute-of-session percentile envelope, inner 60 / outer 80, N = 120. It is kept as a selectable variant and has no public support either.

#### 12.2.3 Context levels (all profiles)

| Level | Formula | Source |
| :--- | :--- | :--- |
| `PDO/PDH/PDL/PDC` | previous regular session O/H/L/C | AlgoBing module 3 (confirmed) |
| `DailyPivot` | `(PDH + PDL + PDC) / 3`, `snap_near` | AlgoBing "Daily Pivot" (confirmed level; the classic formula is inferred) |
| `FCH/FCL` | `H1`, `L1` of the first 1-minute bar; `OR15H/OR15L` = 09:15–09:29 high/low | brief / standard |
| `Strike_n` | `base = round_half_up(O_d / step) * step`; levels `base + n*step` for integer `n` with `strike_min_dist ≤ |level − O_d| ≤ strike_max_dist` | AlgoBing module 2 (confirmed; base rounding inferred) |
| `BlueLine` | `Vwap`: `Σ TP_i·V_i / Σ V_i` over the session so far, `TP = (H+L+C)/3`; at T0 or when `Σ V = 0`, use the mean of `TP` (TWAP) | Club "blue line" exists (confirmed); formula unknown (default inferred) |
| `OI_CE_k / OI_PE_k` (T4) | top-2 call-OI strikes above `spot_ref` and top-2 put-OI strikes below, nearest expiry | §4 Layer A; existing `apply_option_chain_to_zones` |
| `MaxPain` (T4) | existing | §4 Layer D |

OI snapping (T4, optional): a Club or AlgoBing zone centre within `oc_snap_max_steps × step` of an OI wall is moved to the wall strike. Its width is kept, and the non-overlap rule is re-applied.

#### 12.2.4 Footprint zones (`EE-FP`, project design)

These are the existing `ElephantFootprintExtractor` (`zones.rs:396`) rules with three corrections:

```
for each bar i (closed): atr = ATR[i]
  displacement(i): range_i >= disp_atr_mult*atr AND body_i >= disp_body_ratio*range_i
                   AND close in the extreme quarter (bull: H_i - C_i <= 0.25*range_i; bear: C_i - L_i <= 0.25*range_i)
  base: walk back k = i-1 .. i-base_max_bars while range_k <= 1.15*atr AND body_k <= 0.75*atr ; if none, base = {i-1}
  demand (bull): low = min(L_k for k in base ∪ {i}); high = max(max(O_k,C_k) for k in base); high = max(high, low + 0.25*atr)
                 if high - low > 1.80*atr: high = low + 1.80*atr
  supply (bear): mirror
  zone = [snap_down(low), snap_up(high)], created_at = i, active_from = i+1, state = FRESH
  fvg (strict, evaluated at close of i+1): bull L[i+1] > H[i-1]; bear H[i+1] < L[i-1]  → tag FVG (strength +), never changes the label
lifecycle on each later closed bar t:
  FRESH → TESTED on first touch (demand: L_t <= high) ; TESTED → EXHAUSTED on 2nd touch
  any → BROKEN_FLIPPED when close beyond distal edge (demand: C_t < low) ; BROKEN_FLIPPED zones may be used only by E4 retest
  expire when t - created_at > fp_max_age_bars
per session keep the 4 most recent non-overlapping demand and 4 supply zones
labels per bar: active demand zones below close sorted by distance → S1 (nearest), S2 (next); supply above → R1, R2
```

The three corrections: (1) labels by distance; today `S1` or `S2` is chosen by FVG presence. (2) Strict 3-bar FVG; today `close > prev.high` also counts. (3) Explicit lifecycle; today only an `end_index` is found by forward scan. The forward scan is causal only if consumers test `t < end_index`, so the spec replaces it with a per-bar state update.

### 12.3 Output 1 — Direction (`DirectionEngine`)

**Goal:** a bias per confirmed bar, plus a pre-session bias at 09:15, with confidence. It is used as the gate for signals (§12.4).

**Component table** (each component returns an integer in `[−w, +w]`; *ready* means all of its inputs are warmed up and present at the required tier):

| Id | Component | Rule (at bar close `t`) | Weight `w` | Tier |
| :--- | :--- | :--- | :--- | :--- |
| `D1` | Anchor side | `+1` if `C_t > A + 0.10·ATR`; `−1` if `C_t < A − 0.10·ATR`; else 0. `A` = Club anchor if available, else `O_d` | 1 | T0 |
| `D2` | Blue Line side | `+2` if `C_t > BL_t + 0.10·ATR`; `−2` if `C_t < BL_t − 0.10·ATR`; else 0 | 2 | T0 (TWAP) / T1 |
| `D3` | Blue Line slope | `s = BL_t − BL_{t−5}`; `+1` if `s > 0.05·ATR`; `−1` if `s < −0.05·ATR`; else 0 | 1 | T0 |
| `D4` | Prior-day acceptance | `+1` if `C_t > PDH`; `−1` if `C_t < PDL`; else 0 (this also fixes the `ee2_bias` sign bug) | 1 | T0 |
| `D5` | Level acceptance | `+1` if the last 2 closes are above the resistance box top (AB `ResBox.high`, else Club `R1.high`); `−1` if the last 2 closes are below the support box bottom; else 0 | 1 | T0 |
| `D6` | Higher-timeframe trend | on `htf`: `+1` if `EMA20 > EMA50` and `C_htf > EMA50`; `−1` if the mirror holds; else 0 (AlgoBing's HTF background) | 1 | T0 |
| `D7` | Smart-money / sweep event | the most recent valid event from §12.5/§12.6 within `event_lookback_bars`: `side × (2 if strength ≥ 70 else 1)`; 0 if none. Opposite events in the window: use the most recent | 2 | T0+ |
| `D8` | Derivatives flow | the sum of the latest `F6` quadrant (`±1`) and the `F7`/local-PCR tilt (`+1` if `PCR_local > 1.25`, `−1` if `< 0.75`), clamped to `[−2, 2]` | 2 | T3/T4 |
| `D9` | Mid-month window | `±1` toward reversal of the month-to-date stretch (§4 Layer H) when the gate passes; **weight 0 by default** | 0 | T0 |

```
S      = Σ value(Dk) over ready components
M_avail= Σ w(Dk) over ready components             # 11 with everything (9 without derivatives)
raw    = BULL if S >= bias_threshold AND S >= bias_min_frac*M_avail
         BEAR if S <= -bias_threshold AND -S >= bias_min_frac*M_avail
         else NEUTRAL
confidence = min(100, floor(100*|S| / M_avail))      # 0 if M_avail = 0
state machine (per session):
  start of session: state = pre_session_bias (below); if its confidence < 40, start NEUTRAL
  NEUTRAL → raw (BULL/BEAR) immediately
  BULL → BEAR only if raw = BEAR on flip_confirm_bars consecutive closes, OR on 1 close if a BEAR event with strength ≥ 70
         (F1 displacement, F4 SweepReclaim or LiquidityBreak) fired on that bar; mirror for BEAR → BULL
  BULL → NEUTRAL if S < 1 on 2 consecutive closes, or immediately on hard invalidation:
         C_t < SupBox.low (AB) AND C_t < BL_t - 0.10*ATR ; mirror for BEAR
pre_session_bias at 09:15 (daily inputs only): P = D4'(+1 if O_d > PDH, -1 if O_d < PDL, else 0) + D6(1D)
         + latest F8 delivery event (±1) + previous-day F6 quadrant (±1) + previous-EOD local-PCR tilt (±1)
         BULL if P ≥ +2, BEAR if P ≤ −2, else NEUTRAL; confidence = floor(100*|P| / available weight)
```

**Emits** `DirectionSnapshot { instrument, session_date, bar_ts, bias, score: S, max_available: M_avail, confidence, components: [{id, value, ready}], flipped: bool, flip_reason: Option<String> }` on every confirmed bar. It also emits one `pre_session` snapshot with `bar_ts = session open`.

### 12.4 Output 2 — Buy/sell signals (state machine)

**States** per instrument and session: `FLAT → ARMED(setup, side, expires_at) → PENDING_ENTRY(order) → IN_POSITION(sub-state NORMAL | PROBATION) → FLAT`, with a session-level `HALT`. Only one position exists at a time: no pyramiding, no averaging down.

**Direction gate**:

| Bias at signal bar | With-bias setups | Counter-bias setups |
| :--- | :--- | :--- |
| `BULL` / `BEAR` | all enabled | only `E1` with `SweepReclaim.strength ≥ 70` **and** `confidence < 60`; target capped at the first target (no runner) |
| `NEUTRAL` | `E1` (any side) and `E2` at outer zones (`S2`/`R2`, AB box outer half); targets capped at T1 | — |

**Setups** (evaluated at bar close `t`; at most one candidate per side per bar):

| Code | Name | Arm / trigger | Source |
| :--- | :--- | :--- | :--- |
| `E1` | Sweep-and-reclaim reversal | an `F4 SweepReclaim` event confirmed at `t` at a cluster with weight ≥ 2 that coincides (within `cluster_merge_atr`) with a zone or box edge, PDH/PDL, FCH/FCL or an OI wall. Long after a sell-side sweep, short after a buy-side sweep | project design; vendor PD touch filter ("long only after price trades below yesterday's close/low and recovers") is the confirmed seed |
| `E2` | Fresh-zone revisit | the first touch of a `FRESH` footprint zone, Club zone or AB box (support: `L_t ≤ zone.high` and `C_t ≥ zone.low − 0.15·ATR`) with a rejection or engulfing candle (existing `is_directional_long_revisit`: lower wick ≥ 0.35·range, `C − L ≥ 0.55·range`, wick ≥ 0.75·body; or engulfing with body ≥ 0.30·ATR). The zone is consumed | existing Playbook A |
| `E3` | Plus-2 breakout | arm when a bar closes beyond a resistance zone's high with `range ≥ 1.20·ATR` and `body ≥ 0.55·range` (bull). Trigger within the next 2 bars on the first bar whose close stays beyond the zone **and** whose high exceeds the arming bar's high. Disarm if any bar closes back inside. T4: blocked if `F7` shows `CallWriting` at the broken strike | existing Playbook B; "Plus-Two" from the brief |
| `E4` | Breakout retest | after a zone becomes `BROKEN_FLIPPED`, the first pullback that touches the flipped zone and closes back beyond it (hold candle) | vendor-neutral (TWD/standard) |
| `E5` | AlgoBing native (parity) | a bar that touches an AB box/line, a strike line or a PD level (vendor "level touch filter") **and** passes the enabled filters (candle range in `[0.2, 4]·ATR`; hammer: wick ≥ 2·body; Marubozu: body ≥ 0.6·range; volume ≥ 1.5·SMA20 within the last 3 bars). Entry Type 1 = stop order beyond the signal candle (long `snap_up(H_t + buffer)`), valid 3 bars; Entry Type 2 = close crosses the level. Support touch → long, resistance touch → short | vendor blog (mechanism confirmed; thresholds inferred) |

**Common filters**:
- inside `entry_window`;
- `trades_today < max_trades_day` and `losses_today < max_losses_day`;
- not `HALT`;
- **no-trade mid-zone**: no `E1`/`E2`/`E5` when `C_t` is strictly between the inner support and inner resistance **and** within `0.35·ATR` of `BL_t` (the mammoth `EqBand` idea);
- **opposing room**: the distance from entry to the nearest opposing active zone must be ≥ `min_opposing_rr × R`;
- the bar is not an outlier: `|C − O| ≤ 3·ATR`.

**Precedence on a bar:**
1. Exits first (§12.7): `HALT > stop/hard exit > session close > time stop > partial > trail update`.
2. Then entries: `E1 > E2 > E4 > E3 > E5`.
3. If a long and a short candidate both pass, emit `NO_TRADE{reason: CONFLICT}` and take neither.

**Fill.** Market setups fill at the open of bar `t+1`. If that open is already beyond the soft stop (gap through the stop), cancel and emit `NO_TRADE{reason: GAP_THROUGH_STOP}`. Stop-entry orders (`E5` Type 1) fill at `max(order, open)` for longs when touched within their validity.

**Invalidation of armed setups:** session end, expiry of the arm window, or the opposite zone event. Consumed zones never re-arm `E2` in the same lifecycle.

### 12.5 Output 3 — Smart-money / operator entry detectors

Every detector emits a `SmartMoneyEvent`:

```
SmartMoneyEvent {
  event_id: sha256(instrument | kind | bar_ts | ref_price),  // deterministic
  instrument, kind, side: Bull | Bear, bar_index, bar_ts /* close time */,
  ref_price, zone_low: Option, zone_high: Option, strength: 0..=100,
  evidence: Vec<EvidenceTag { name, value: Decimal|String }>,  // every condition that fired, with its measured value
  data_tier, valid_until_bar, detector_id
}
```

| Id | Event kind(s) | Rule and thresholds (confirmed bar) | Strength | Tier | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `F1` | `ElephantDisplacement` | `range ≥ 1.35·ATR`, `body ≥ 0.55·range`, close in the extreme quarter | `40 + 20·min(1, (range/ATR − 1.35))` `+20` if `V ≥ 1.5·SMA20(V)` (T1) `+20` if it closes beyond a zone/level | T0 | concept confirmed (Velez elephant bar); thresholds from repo, inferred |
| `F2` | `FootprintZoneCreated` | §12.2.4 base + displacement; tag `FVG` at `i+1` | `50` `+20` FVG `+15` volume `+15` if the zone overlaps an AB box or OI wall | T0 | project design (inferred) |
| `F3` | `Absorption` | at a support (resistance) zone: `V ≥ 2.0·SMA20(V)` **and** `range ≤ 0.6·ATR` **and** close in the upper (lower) half of the bar; or two consecutive such bars | `50` `+25` if two bars `+25` if a later bar breaks the absorption range in the event direction (emitted as a separate `AbsorptionConfirmed` event) | T1 | inferred (Wyckoff effort-vs-result) |
| `F4` | `SweepReclaim`, `LiquidityBreak` | §12.6.2 | §12.6.2 | T0 (+T1/T3 bonuses) | seed confirmed (vendor PD touch filter); rule inferred |
| `F5` | `OpeningDrive`, `OpeningAbsorption` | first 1m bar: **Drive** if `body ≥ 0.6·range` and `range ≥ 1.5 × median(first-bar range, last 20 sessions)`, side = candle colour. **Absorption** if `gap_kind = GapDown` (or `O1 < PDC − 0.25·ATR_D`), lower wick ≥ `0.5·range` and `C1 ≥ L1 + 0.67·range` → Bull; mirror for gap up → Bear | Drive 60, Absorption 70 | T0 (needs 1m) | inferred (§2 "first 1m candle" narrative) |
| `F6` | `LongBuildUp`, `ShortCovering`, `ShortBuildUp`, `LongUnwinding` | futures price change `ΔP` and OI change `ΔOI/OI` over the window. Intraday: session-to-date at each bar, thresholds `|ΔP| ≥ 0.25·ATR_D` and `|ΔOI/OI| ≥ 0.5%`. EOD (bhavcopy, usable from the next session): `|ΔP| ≥ 0.25·ATR_D`, `|ΔOI/OI| ≥ 2%`. Quadrant: (+,+) LongBuildUp Bull; (+,−) ShortCovering Bull; (−,+) ShortBuildUp Bear; (−,−) LongUnwinding Bear | build-up 70; covering/unwinding 50 | T3 | concept confirmed (standard NSE F&O analysis); thresholds inferred |
| `F7` | `CallWriting`, `CallUnwinding`, `PutWriting`, `PutUnwinding` | per wall strike (top-2 CE above spot, top-2 PE below): `ΔOI ≥ +5%` of that strike's OI with premium down → *Writing*; `ΔOI ≤ −5%` with premium up → *Unwinding*. Sides: CallWriting Bear, CallUnwinding Bull, PutWriting Bull, PutUnwinding Bear. Also emits `PCR_local` over strikes inside `[S2, R2]` | `50 + min(50, |ΔOI%|)` | T4 | concept from §4 Layer B (inferred) |
| `F8` | `DeliveryAccumulation`, `DeliveryDistribution` | EOD day `d`: `DELIV_PER_d ≥ 1.5 × SMA20(DELIV_PER)` **and** `DELIV_QTY_d ≥ 1.5 × SMA20(DELIV_QTY)`; `CLV = ((C−L) − (H−C)) / (H−L)`; Accumulation if `CLV ≥ +0.3`, Distribution if `CLV ≤ −0.3`. Dated `d`, valid from session `d+1` for 5 sessions | `50 + 25·min(1, ratio − 1.5)` `+25·|CLV|` | T2 | inferred |
| `F9` | `MidMonthWindow` (context flag) | session date in `[14, 16]` (shifted to the nearest trading day) and `|C − O_month| / ATR_D ≥ 2.5`; side = against the month-to-date move | fixed 50; direction weight 0 by default | T0 | unverified (brief) |

**Degraded operation.**
- A cash instrument without F&O runs `F1–F5` and `F8`; `F6` and `F7` are absent and excluded from `M_avail`.
- A spot index without volume (T0) runs `F1`, `F2`, `F4` and `F5` with the volume bonuses off, and `F3` off. If a futures contract is mapped, `F6` runs on the future and the event is attached to the index.
- Missing data never produces a fake "no event". A detector whose tier is unavailable reports `unavailable` in the run metadata (`PortError::unavailable` at the port boundary).

### 12.6 Output 4 — Stop-hunt / SL-sweep avoidance

#### 12.6.1 Liquidity map (where retail stops cluster)

Recomputed at every bar close from levels known at that time:

| Class | Levels | Weight |
| :--- | :--- | :--- |
| Prior day | `PDH`, `PDL` (3); `PDC` (1) | as listed |
| Opening | `FCH`, `FCL` (2); `OR15H`, `OR15L` after 09:30 (2) | |
| Intraday extremes | session high/low so far (2) | |
| Swings | confirmed fractal pivots (2 left / 2 right, known at `pivot + 2`) on the execution timeframe (1); **equal highs/lows**: two pivots within `0.10·ATR` (2) | |
| Round numbers | strikes / round steps (1); a strike that is also a top-2 OI wall (2) | |
| Zone edges | AB box outer edges, Club zone outer edges, footprint distal edges (2) | |

- **Merge:** levels within `cluster_merge_atr·ATR` of each other form one cluster at the weight-averaged price; the weights add up.
- **Side:** a cluster above price is buy-side liquidity (`BSL`: short-sellers' stops and breakout buy-stops); one below is `SSL`.
- A cluster is *consumed* after it produces a `SweepReclaim` or `LiquidityBreak`. It re-arms only after price moves more than `1·ATR` away from it and comes back.

#### 12.6.2 Sweep detector (`F4`)

For each active cluster `ℓ` (price `P`, side `SSL`, mirror for `BSL`):

```
poke at bar t   : L_t < P - pen_min   where pen_min = max(tick, pen_min_atr*ATR)
depth           = (P - L_t) / ATR
if depth > pen_max_atr: no sweep candidate (treat as possible break)
reclaim         : first bar u in [t, t+K-1] with C_u > P            (K = sweep_reclaim_bars)
abort (break)   : any bar v in [t, u) with C_v < P - break_close_atr*ATR, or no reclaim by t+K-1
                  → emit LiquidityBreak{side: Bear for SSL, ref_price: P, depth} at the bar it becomes certain
on reclaim at u → emit SweepReclaim{side: Bull for SSL, ref_price: P, sweep_extreme: min(L_t..L_u), depth, reclaim_bars: u-t}
strength = 40
         + 15 if 0.10 <= depth <= 0.60                        # typical sweep band (§12.8.2)
         + 15 if poke-bar wick beyond P >= 0.40*range_t        # rejection
         + 15 if V_t >= 1.5*SMA20(V)  (T1)                      # stop-run volume
         + 10 if u == t                                         # same-bar reclaim
         + 10 if cluster weight >= 4                            # multi-level confluence
         + 10 if futures ΔOI over [t,u] > 0  (T3)               # trapped breakout sellers
         clamp to [0, 100]
```

#### 12.6.3 Stop placement that avoids hunted levels

```
b_sweep = max(2*tick, q_sweep_atr*ATR)   # q_sweep_atr = rolling p90 of SweepReclaim depth for this instrument and TF
                                         # over the last 60 sessions if ≥ 30 samples, else the TF default (§12.1)
candidate:
  E1 (sweep reclaim)     → sweep_extreme ; buffer = max(2*tick, post_sweep_buffer_atr*ATR)   # liquidity already taken
  E2/E5 at a zone        → zone outer edge (demand low / supply high) ; buffer = b_sweep
  E3/E4 (breakouts)      → back edge of the whole broken zone (mammoth Mode B) ; buffer = b_sweep
soft = candidate - buffer            (long; mirror for short), snap_down
S0 cluster push (max 2 passes; long shown): for every active cluster c with weight >= 2, excluding the cluster this E1 just swept,
   the entry zone's own edges (already covered by the buffer) and consumed clusters: if soft < c.price < soft + b_sweep        # a sweep of c would reach the stop
                          or soft - b_sweep/2 <= c.price <= soft    # stop parked on or just past an obvious level
   then soft = snap_down(c.price - b_sweep)                         # never park at an obvious level
hard = soft - hard_extra_atr*ATR     (snap_down)                                        # catastrophic, intrabar
R    = entry - soft                  # R and targets use the soft stop
if R > max_r_atr*ATR or R <= 0: skip (NO_TRADE{reason: R_TOO_WIDE})
size = floor(risk_budget / ((entry - hard) * lot_size)) lots    # sized on the hard stop, so the worst-case loss ≤ budget
```

**Invalidation mode `SweepShield`** (default; `Touch` and `Close` remain selectable):
- The soft stop is evaluated **only on confirmed closes**, on the underlying spot/futures price and never on option premium. The hard stop is touch-based intrabar and fills at `min(hard, open)` for longs if the bar gaps through it.
- At a close `C` below `soft` (long):
  - **exit immediately at that close** if `(soft − C) ≥ probation_max_atr·ATR`; or if (T1) `V ≥ 1.35·SMA20(V)` and the bar is a bearish `PAT_SLASH`/`PAT_ENGULFING`; or if a `LiquidityBreak` against the position fired at a cluster with weight ≥ 3;
  - otherwise enter `PROBATION` for 1 bar: if the next close is `≥ soft`, stay in the trade and emit `ProbationSaved`; else exit at that close and emit `ProbationFailed`.
- With no volume (T0), skip the volume condition.

#### 12.6.4 How sweeps feed direction and entries

- `SweepReclaim(SSL)` is a bullish `D7` event and arms `E1` long. `SweepReclaim(BSL)` is bearish and arms `E1` short.
- `LiquidityBreak` above `BSL` is a bullish continuation event (`D7` `+`). It never arms `E1`; it may help `E3`/`E4`.
- A stop-out that is followed within `K` bars by a `SweepReclaim` of the same cluster may re-enter once via `E1` (counted against `max_trades_day`).

#### 12.6.5 Measuring hunt avoidance in backtests

Report these per run and per setup, for the three stop modes A/B/C: **A** naive (stop at the candidate level, `Touch`), **B** buffered (`soft`, `Touch`), **C** `SweepShield`.

- `stop_hunt_rate_pct`: among trades exited by a stop, the share where, within `M = 12` bars after the exit bar, price trades back through the entry **and** reaches `entry + 1R` (long; mirror for short).
- `false_sweep_stop_rate_pct`: the existing KPI (stopped out, but a stop `0.5·ATR` deeper would have survived and the horizon close is profitable). Keep it for continuity.
- `probation_saved`, `probation_failed`, `probation_net_r` = Σ over probation trades of (realised R with probation − realised R had the trade exited at the first close below soft), by counterfactual replay.
- `sweep_precision_pct`: the share of `SweepReclaim` events where price moves `≥ 1·ATR` in the reclaim direction before moving `0.5·ATR` beyond the sweep extreme, within 12 bars.
- The usual expectancy, PF, max drawdown (R), average loss (R) and trade count, all net of costs.
- Guideline for accepting C over A: `stop_hunt_rate_pct` falls by ≥ 30% relative, with no drop in net expectancy on out-of-sample data.

### 12.7 Risk and trade management

- **R.** `R = |entry − soft|` (§12.6.3). Position size is computed on `|entry − hard|`, so the worst-case loss, a hard stop without slippage, is at most `risk_per_trade_pct × equity` (HIGH-volatility regime: `× 0.5`, as in `ee2_risk`).
- **Targets.** `T_k = entry ± targets_r[k] × R`; defaults 3R / 4R / 5R (brief; vendor supports "risk-reward multiple" targets). `target_mode = RMultiple` (default) or `NextZone`. In `NextZone` mode, if the nearest opposing zone's proximal edge is nearer than `T1` but at least `min_opposing_rr × R` away, `T1` becomes that edge.
- **Partials.** Book `50%` at `T1` and move the stop to breakeven plus round-trip costs (in price units, `snap_up` for longs). Book `25%` at `T2`. The last `25%` exits at `T3` or on the trail. Quantities round down to whole lots; any remainder goes to the last leg.
- **Trailing** (after `T1` only): a chandelier on closes, `stop = max(stop, highest_close_since_entry − trail_atr × ATR)` for longs. A stop never loosens.
- **Time stop ("6-candle rule", brief).** If `time_stop_bars` bars after entry the maximum favourable excursion is `< time_stop_min_mfe_r × R`, exit at that bar's close.
- **Session close.** Exit any open quantity at the close of the first bar ending at or after `square_off`. Nothing is held overnight.
- **One position.** Signals while in a position are logged as `NO_TRADE{reason: IN_POSITION}`. After `max_losses_day` losses or a daily loss of `≥ 1.5%`, the session goes to `HALT`.
- **Same-bar ambiguity.** If a bar touches both the hard stop and a target, assume the stop came first.
- **Counter-bias or NEUTRAL trades** close fully at `T1` (no runner).

### 12.8 Output records, empirical checks, and mismatches with the existing code

#### 12.8.1 Records an implementation must emit

| Record | Fields (new fields in **bold**) | Existing type to extend |
| :--- | :--- | :--- |
| Level line | `session_key, label (S1_line…R2_line, PDH, PDL, PDC, PDO, DailyPivot, FCH, FCL, OR15H, OR15L, Strike_n, BlueLine, OI_CE_k, OI_PE_k, MaxPain), price, start_index, end_index`, **`source_model` (`EE-AB`/`EE-EC`/`EE-FP`/`CTX`)**, **`ready`** | `ExtractedLevelLine` (`pipeline/types.rs:223`); `tantra-core` `Level`/`LevelKind` |
| Zone band | `id, label, polarity, center, low, high, outer_sl, start_index, end_index`, **`source_model`, `state` (FRESH/TESTED/BROKEN_FLIPPED/EXHAUSTED), `touch_count`, `strength`, `tags` (FVG, OI_SNAPPED)** | `ExtractedZoneBand` (`types.rs:200`) |
| Session map | `slice, atr_at_open, sl_buffer, bands`, **`session_open`, `anchor` (`A`, `anchor_quality`), `gap_kind`, `ab_ready`, `club_ready`** (and `equilibrium` split into `BlueLine` and `anchor`) | `SessionZoneMap` (`types.rs:238`) |
| Direction | `DirectionSnapshot` (§12.3) | **new** (`tantra-core` DTO) |
| Smart-money event | `SmartMoneyEvent` (§12.5); sweeps are `kind ∈ {SweepReclaim, LiquidityBreak}` with **`sweep_extreme`, `depth_atr`, `reclaim_bars`, `cluster_weight`** in `evidence` | **new** (`tantra-core` DTO) |
| Entry signal | `bar_index, direction, entry_price, band_*, atr, is_sweep_reclaim, hint`, **`setup_code` (E1–E5), `fill_rule`, `soft_stop`, `hard_stop`, `one_r`, `targets[]`, `bias_snapshot_ref`, `evidence_event_ids[]`, `profile`** | `EntrySignal` (`types.rs:274`); `tantra-core` `StrategySignal` |
| No-trade | **`NoTrade{bar_ts, reason ∈ CONFLICT, GAP_THROUGH_STOP, R_TOO_WIDE, MID_ZONE, NO_ROOM, WINDOW, HALT, IN_POSITION, COUNTER_BIAS}`** | **new** (`ee2` already emits `NO_TRADE:CONFLICT`) |
| Trade | `entry/exit idx & price, stop, target, one_r, stopped_out, false_sweep_trap, hit_target, gross_r, net_r`, **`exit_reason` (SOFT_CLOSE, HARD_TOUCH, PROBATION_FAILED, TARGET_k, TRAIL, TIME_STOP, SESSION_CLOSE), `probation_saved: u8`, `legs[]`** | `SimulatedTrade` (`types.rs:352`) |
| KPIs | existing, plus **`stop_hunt_rate_pct`, `probation_saved`, `probation_failed`, `probation_net_r`, `sweep_precision_pct`** | `StrategyKpis` (`types.rs:385`) |

#### 12.8.2 Empirical checks run for this revision (research statistics, scratch scripts not committed)

**(a) AlgoBing level hypotheses.** Data: NSE daily bars of 40 liquid symbols, 2021-01 to 2026-12, `N = 20`, 58,320 symbol-sessions, from the `tantra-data` `views/market/bars` 1d parquet. One session = one day; a level is "touched" if the day's high/low reaches it.

| Hypothesis | Touch rate of S-inner / S-outer / R-inner / R-outer | Comment |
| :--- | :--- | :--- |
| H3 legacy (one-sided, asymmetric; today's code) | 66.6% (P35dn) / 76.2% (P25dn) / 38.6% (P63up) / 28.8% (P74up) | strongly lopsided by construction; the "S1 breached 75%" finding in §9 |
| **H1 signed pooled (default)** | **66.6% (P35) / 47.3% (P25) / 72.4% (P63) / 53.0% (P74)** | symmetric: inner levels ~70%, outer ~50% |
| H2 per-side symmetric (4 per side) | inner P25 79.6 / 73.6 … outer P74 28.0 / 24.5 | plausible; 8 lines, not 4 |
| full-range percentiles from open | 27.6 … 8.4 | levels too far away; rejected |

The share of touched levels where the session close was back on the open side is ≈ 49–53% for every hypothesis. So no hypothesis shows a close-to-close "level edge" on daily data. The choice of H1 rests on the vendor text plus the symmetry, not on profitability.

**(b) Sweep depths** (calibrate `q_sweep_atr`, `probation_max_atr`).
- Daily PDH/PDL, sessions opening inside the prior range (44,926 sessions, 40,743 pokes): 52.1% of pokes closed back inside (sweeps). Sweep depth in `ATR_D`: p50 0.16, p75 0.28, **p90 0.44**, p95 0.57. Genuine breaks: p50 0.54.
- P(sweep | poke depth ≤ x): 0.97 at 0.10, 0.85 at 0.25, **0.77 at 0.35**, 0.69 at 0.50.
- NIFTYBEES 5m (60 sessions), first poke per level per session, reclaim = close back inside within 3 bars:

  | Level | Reclaimed pokes | Reclaim depth p90 (ATR_5m) |
  | :--- | :--- | :--- |
  | first-5m high | 57% | 0.67 |
  | first-5m low | 76% | 0.81 |
  | PDH | 61% | 0.81 |
  | PDL | 31% | 1.08 |

  This gives the TF defaults: 1D 0.45, 5m 0.80. The 15m and 1m defaults are inferred, pending calibration.

#### 12.8.3 Mismatches between this spec and the current code (each is a work item in §12.13)

1. `ElephantZonesExtractor` (Rust `zones.rs:135`, Python `sdk/primitives.py:194`):
   - uses H3 per-side asymmetric percentiles;
   - anchors on the "equilibrium" `0.5·C1 + 0.5·prev_pivot` instead of `O_d`;
   - floors distances at `0.5·ATR`/`1·ATR`, which distorts the percentiles;
   - sizes bands with an ATR half-width instead of percentile boxes;
   - uses `round_dp(2)` instead of tick snapping.
2. `ElephantClub1mExtractor` (`zones.rs:874`): `Percentile1m` has the same H3 issue and anchors on the equilibrium. `Ore1m` bands can overlap (TV-2: R1/R2 overlap by 4.00 before the fix). There is no `anchor_quality`, and `Hl2`/`Hlc3`/fitted multipliers are not parameters.
3. `ElephantFootprintExtractor` (`zones.rs:396`): labels `S1`/`S2` by FVG presence instead of distance; the FVG test accepts `close > prev.high`; zone liveness comes from a forward-scanned `end_index` rather than a per-bar lifecycle; no strength.
4. `ElephantFootprintSignalFilter` (`signals.rs:401`): enters at the signal-bar close; has no direction gate (only an EMA/ADX regime); no `E1` sweep-reclaim setup; `is_sweep_reclaim` is only a flag.
5. `StopPolicyMode` / `OuterBufferStopPolicy` (`types.rs:300`, `stops.rs:21`):
   - no `SweepShield` mode, no probation, no hard/soft split;
   - single partial (`PartialAndTrail`);
   - the 6-bar stagnation rule is hard-coded with `stagnation_min_r = 0`;
   - no cluster-aware stop push;
   - `false_sweep_trap` is the only hunt metric.
6. `tantra-core` `LevelKind` lacks `FirstCandleHigh/Low`, `DailyPivot`, `BlueLine`, `LiquidityCluster`, `FootprintDemand/Supply`, `AlgoBingBox`, and separate `PrevDayHigh/Low/Close` (today there is one `PreviousDayOhlc`). `SignalKind` lacks `SweepReclaim` and `PlusTwoBreakout`. There is no `SmartMoneyEvent` or `DirectionSnapshot` DTO (overlaps `tantra-core` gap 0019).
7. `ee_club_v2/ee2_bias.py:36`: a PDH/PDL breakout adds `+1` for either side (a close below PDL should score `−1`). `ee2_zones.decimal_percentile` uses linear interpolation while everything else uses nearest-rank.
8. The Python `strategies/elephant_edge.py` mirrors items 1–5 and needs the same changes.
9. `scripts/reverse_engineer_elephant_club.py`:
   - its hypothesis space has no session-open anchor and no signed-pooled percentiles;
   - it fits zone *centres* only;
   - its 10-feature ridge "linear fit" overfits with fewer than about 12 sessions;
   - its self-test is circular (it plants the formula it then recovers).

### 12.9 Test vectors (golden, exact `Decimal`) and property tests

All vectors use `tick = 0.05` unless stated otherwise.

**TV-1 — AlgoBing H1 map.** `N = 5` (so `ab_min_sessions = 5`), `O_d = 101.30`.

Prior sessions (O, H, L, C): (100.00, 101.20, 99.40, 100.80), (100.80, 101.50, 100.10, 101.00), (101.00, 101.40, 99.90, 100.20), (100.20, 101.80, 100.00, 101.60), (101.60, 102.10, 100.70, 101.10).

- `U = [1.20, 0.70, 0.40, 1.60, 0.50]`, `Dn = [0.60, 0.70, 1.10, 0.20, 0.90]`.
- Sorted `X = [−1.10, −0.90, −0.70, −0.60, −0.20, 0.40, 0.50, 0.70, 1.20, 1.60]`.
- Nearest-rank: P25 → rank 3 → −0.70; P35 → rank 4 → −0.60; P63 → rank 7 → 0.50; P74 → rank 8 → 0.70.
- Expected lines: **L1 = 100.60, L2 = 100.70, L3 = 101.80, L4 = 102.00**.
- `min_w = max(0.10, 0.05 × median range 1.50 = 0.075) = 0.10`.
- Expected boxes: **SupBox [100.60, 100.70]**, **ResBox [101.80, 102.00]**, `ready = true`.
- Contrast: H3 legacy gives S1 = S2 = 100.70 and R1 = R2 = 102.50. H2 gives upper lines 101.80, 101.80, 102.50, 102.50 and lower lines 100.70, 100.70, 100.40, 100.40.

**TV-2 — Club map, default model.**
- Inputs: first 1m bar O1 = 24000.00, H1 = 24032.00, L1 = 23988.00, C1 = 24020.00; `ATR_1m = 18.00`.
- `A = 24020.00`, `Rg = max(44.00, 18.00) = 44.00`.
- Centres: R2 = 24135.20, R1 = 24091.20, S1 = 23948.80, S2 = 23904.80.
- `hw0 = max(16.808, 4.50, 24.00) = 24.00`. Non-overlap: `min(44.00, 44.00) − 0.10 = 43.90`, halved = 21.95, so **hw = 21.95**.
- Expected bands: **R2 [24113.25, 24157.15], R1 [24069.25, 24113.15], S1 [23926.85, 23970.75], S2 [23882.85, 23926.75]**.
- Today's code (`round_dp(2)`, no non-overlap rule) would emit R1 high 24115.19 > R2 low 24111.19 (overlap 4.00).

**TV-3 — Footprint zone and `E2` revisit.** `ATR = 10.00` throughout; `q_sweep_atr = 0.45` (calibrated value).

Bars (O, H, L, C):

| Bar | O | H | L | C | Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| i−3 | 95.0 | 100.0 | 86.0 | 99.0 | range 14 > 11.5 stops the base scan |
| i−2 | 99.0 | 100.0 | 98.0 | 99.5 | base |
| i−1 | 100.0 | 103.0 | 99.0 | 101.0 | base |
| i | 101.0 | 116.0 | 100.5 | 115.0 | displacement: range 15.5 ≥ 13.5, body ratio 0.903, close in top quarter |
| i+1 | 115.0 | 117.0 | 112.0 | 116.0 | strict FVG: 112.0 > H[i−1] 103.0 |

- Expected zone: **demand [98.00, 101.00]**, created at `i`, active from `i+1`, tag `FVG` set at `i+1`.
- `F1` event at `i`: strength `40 + 20·min(1, 0.20) = 44` (no volume, no level).
- Revisit bar `j`: (104.0, 104.5, 99.5, 103.5): lower wick 4.0 ≥ 1.75, `C − L = 4.0 ≥ 2.75`, so `E2` long. Assume bias `BULL` and no opposing zone within 1.35R.
- Fill at the next open 103.60. Expected: **soft 93.50, hard 88.50, R 10.10 (1.01 ATR), T1/T2/T3 = 133.90 / 144.00 / 154.10**. The zone is consumed (state `TESTED`).

**TV-4 — Sell-side sweep and `E1`.**
- Inputs: `PDL = 100.00` (cluster weight 3), `ATR = 1.00`, `SMA20(V) = 10000`.
- Bar t (10:05): O 100.40, H 100.50, L 99.70, C 100.20, V 21000.
- Depth 0.30 (in the [0.10, 0.60] band). Poke-bar wick beyond P is `P − L = 0.30 = 0.375·range 0.80`, which is **below** 0.40, so no wick bonus. Volume ratio 2.1 ≥ 1.5. Same-bar reclaim.
- Expected: **`SweepReclaim{side: Bull, ref_price 100.00, sweep_extreme 99.70, depth_atr 0.30, reclaim_bars 0, strength 40+15+15+10 = 80}`**.
- `E1` long fills at the next open 100.25. Expected: **soft = snap_down(99.70 − 0.25) = 99.45, hard 98.95, R 0.80, T1/T2/T3 = 102.65 / 103.45 / 104.25**; size on 1.30 per unit. The swept PDL is exempt from S0.

**TV-5 — Direction.**
- Inputs (T1 cash, no derivatives): `A = 24020`, `ATR = 12`, `C_t = 24060`, `BL_t = 24045`, `BL_{t−5} = 24030`, `PDH = 24100`, `PDL = 23900`, HTF `EMA20 > EMA50` with close above EMA50; a bull `SweepReclaim` of strength 80 eight bars ago.
- Components: D1 +1, D2 +2, D3 +1 (slope 15 > 0.6), D4 0, D5 0, D6 +1, D7 +2 → `S = 7`. `M_avail = 9` (D8 not ready, D9 weight 0).
- Expected: **BULL, confidence floor(700/9) = 77**.
- Next two closes score `S = −4`: the first leaves the bias `BULL`, the second flips it to **BEAR** (`flip_confirm_bars = 2`). If the first of those bars had carried a bear `F1` with strength ≥ 70, the flip happens on that bar.

**TV-6 — SweepShield probation** (continuing TV-4: entry 100.25, soft 99.45, hard 98.95, `ATR = 1.00`).
- Bar k: O 99.80, H 99.90, L 99.30, C 99.38, V 9000 (not a slash). `soft − C = 0.07 < 0.35`, so **PROBATION**.
  - (a) Next close 99.60 → stay, `ProbationSaved`.
  - (b) Next close 99.20 → exit at 99.20 = **−1.3125R**, `ProbationFailed`; `probation_net_r` contribution = −1.3125 − (−1.0875) = **−0.225**.
  - (c) Next bar O 99.30, L 98.90 → hard touch, fill **98.95 = −1.625R**.
- Alternative bar k with L 98.97 and C 98.99: `soft − C = 0.46 ≥ 0.35`, so **immediate exit at 98.99 (−1.575R)**.

**TV-7 — Plus-2 breakout rejected by the R cap.**
- Resistance box [101.80, 102.00], `ATR = 0.50`, `q_sweep_atr = 0.80`.
- Arming bar: O 101.70, H 102.45, L 101.65, C 102.40 (range 0.80 ≥ 0.60, body ratio 0.875, close > 102.00), so **ARM**, `trigger = 102.45`.
- Bar +1: H 102.42, C 102.30 (outside, no break) → wait.
- Bar +2: H 102.60, C 102.55 → `E3` trigger.
- Next open 102.60; soft = `snap_down(101.80 − 0.40) = 101.40`, so `R = 1.20 = 2.4·ATR > 2.0`. Expected: **`NO_TRADE{R_TOO_WIDE}`**, and the zone is not consumed.

**TV-8 — Futures quadrant (`F6`, intraday).**
- Inputs: session-start future 24000.0 with OI 10,000,000; at bar t 24120.0 with OI 10,080,000; `ATR_D = 200`.
- `ΔP = 120 ≥ 50` and `ΔOI/OI = 0.8% ≥ 0.5%`. Expected: **`LongBuildUp{Bull, strength 70}`**.

**TV-9 — Delivery accumulation (`F8`).**
- Inputs: `DELIV_PER = 62` vs SMA20 38 (ratio 1.6316); `DELIV_QTY` ratio 1.80; day H 110, L 100, C 108, so `CLV = 0.60`.
- Expected: **`DeliveryAccumulation{Bull, strength floor(50 + 25·0.1316 + 15) = 68}`**, valid for the next 5 sessions starting `d+1`.

**Property tests and invariants** (proptest / hypothesis; all in `tests/`):
1. **Causality.** Mutating any bar after `t` never changes any record dated `≤ t` (levels, events, direction, signals, trades up to `t`).
2. **AB ordering.** `L1 ≤ L2 < O_d < L3 ≤ L4`; boxes are non-empty with width ≥ `min_w`; every value is a multiple of `tick`.
3. **Translation invariance.** Adding `k` (a multiple of tick) to every price shifts every level, zone and stop by exactly `k`, and leaves events and bias unchanged.
4. **Mirror symmetry (H1, unsnapped).** Reflecting the history about `O_d` with percentile pairs `(p, 100 − p)` maps SupBox onto ResBox.
5. **Club non-overlap.** `S2.high < S1.low`, `S1.high < A < R1.low`, `R1.high < R2.low`, each gap ≥ `min_sep`.
6. **Decimal only.** No `f32`/`f64` in the module's public API or arithmetic (clippy `disallowed_types` in `tantra-market-compute`; a Python test asserts every emitted numeric is `Decimal`).
7. **One position.** At most one open position at any time; trade intervals never overlap; all positions are flat by the square-off bar; no entries outside `entry_window`.
8. **Stops.** For longs, `hard < soft < entry`, `R > 0` and `R ≤ max_r_atr·ATR`. No non-exempt cluster with weight ≥ 2 lies in `(soft, soft + b_sweep)`.
9. **Probation.** With `SweepShield`, a wick-only breach of `soft` never exits unless `hard` is touched. Probation lasts at most 1 bar.
10. **Direction.** `confidence ∈ [0, 100]`; components that are not ready never move `S`; a flip happens only under the §12.3 rules.
11. **First touch.** A zone produces at most one `E2` per lifecycle; consumed zones are never re-armed.
12. **Determinism.** The same inputs give byte-identical outputs and `event_id`s.
13. **Negative cases.**
    - Missing 09:15 bar: `anchor_quality = Degraded` or `Missing`, with no Club map when Missing.
    - All-zero volume: volume terms are skipped and nothing divides by zero.
    - Zero-range bars are ignored by the candle predicates.
    - Holidays are not counted in `N`.
    - Daily `exec_tf` returns a typed error.
14. **Golden vectors.** TV-1 to TV-9 match exactly.

### 12.10 Reverse-engineering evidence table

#### 12.10.1 Evidence

| # | Formula / rule | Source (§12.12 id or repo file) | Confidence | Observation that would settle it |
| :--- | :--- | :--- | :--- | :--- |
| 1 | AB anchor = session open | AB1, AB2 | confirmed | — |
| 2 | AB distances come from previous sessions' intraday ranges, as percentiles | AB1, AB2 | confirmed (concept) | — |
| 3 | AB has 4 levels per session; lower percentiles = support, upper = resistance; example inputs 25/35/63/74 | AB1 (Dec-8 notes), AB2 | confirmed (numbers are examples) | the inputs panel defaults (visible to licensees) |
| 4 | AB distribution = signed pooled excursions (H1), boxes P25–P35 and P63–P74 | this doc §12.8.2(a) | **inferred** | ≥ 3 sessions of plotted level prices (data-window values) plus the prior 20 daily OHLC; the number of lines (4 vs 8) separates H1/H3 from H2; fit with fitter work item 12 |
| 5 | Nearest-rank percentile | LS1 (LuxAlgo `percentile_nearest_rank`, open-source analogue) | inferred by analogy | same as #4 (nearest-rank vs linear differ by sub-tick amounts on large `N`; use small-history sessions) |
| 6 | Lookback `N = 20` | repo default (`rolling_window: Some(20)`) | **unknown** | fit `N` in 5..60 on the #4 observations |
| 7 | Session-fixed; D/W/M session choice; consistent on HA/Renko | AB1 | confirmed | — |
| 8 | Strike levels from session open, interval 50/100, min/max distance, solid/dotted lines | AB1, AB2 | confirmed (base rounding inferred) | one session's strike lines vs `O_d` |
| 9 | PD OHLC levels; touch filter "long only after trading below PDC/PDL and recovering" | AB1, AB2 | confirmed | — |
| 10 | Filters: candle range/body/wick limits, hammer by wick:body, Marubozu (volatility-adaptive), volume participation valid for a limited number of candles, daily pivot, HTF background | AB1, SA1 | confirmed (thresholds unknown) | the inputs panel |
| 11 | Strategy: stop order beyond signal candle ± buffer; SL/TP types; entry 09:15–14:30, exit 15:10–15:30; trade count limit | AB2 | confirmed (strategy variant) | — |
| 12 | Club: zones for entry/SL/target, green zone, second zone, blue line, optional bull/bear signals; only V1 public | EC1, EC2 | partially confirmed (qualitative) | — |
| 13 | Club anchored on the 09:15–09:16 1m close, 2 supports + 2 resistances | project brief | user-observed, **unverified** | ≥ 3 sessions of zone top/bottom prices plus the first 1m OHLC → fitter (`--input`) |
| 14 | Club zone formula `C1 ± 1.618/2.618 × max(range, ATR)`, half-width 0.382 | repo hypothesis (`zones.rs` `Ore1m`, fitter self-test) | **unknown** | same as #13; fitter must reach MAE ≤ 1 tick |
| 15 | Blue Line = session VWAP | `ee_club_v2` A1 | **unknown** | blue-line values at 5 timestamps on 3 sessions vs VWAP / TWAP / zone-mid / range-mid |
| 16 | Elephant bar = large-range, large-body candle | VZ1 | confirmed concept; thresholds (1.35·ATR, 0.55) inferred from repo | event study of thresholds |
| 17 | Base + displacement zones, first-touch revisit, Plus-2 breakout | repo v4 (§9, `zones.rs`, `signals.rs`) | project design | backtests only |
| 18 | 3R/4R/5R targets, 6-candle time stop, mid-month window | project brief | **unverified** (design choices) | — |
| 19 | Sweep depth defaults (1D p90 0.44 ATR_D; 5m p90 0.67–1.08 ATR) | §12.8.2(b) | fitted from data | recalibrate per instrument (rolling p90) |
| 20 | Probation threshold 0.35 ATR | mammoth §7 + §12.8.2(b) P(sweep ∣ depth ≤ 0.35) = 0.77 | inferred / fitted | A/B per §12.6.5 |
| 21 | Futures OI quadrant semantics | FO1 (standard NSE F&O analysis), repo `derivatives_futures` | confirmed concept; thresholds inferred | event study on F&O bhavcopy |
| 22 | Option-wall ΔOI writing/unwinding | §4 Layer B | inferred | event study on the 2026-10-19..12-23 bhavcopy chains |
| 23 | Delivery-% accumulation | — | inferred | event study on `sec_bhavdata_full` |
| 24 | TWD "Elephant Edge V3" = swing-cluster zones (not Club) | TW1 | confirmed | — |

#### 12.10.2 Observation-capture protocol (clean-room; outputs only)

A licensee records only what the chart displays: data-window values of each plotted line or box, the inputs panel values, the chart timeframe and the session date. The protocol is ≥ 5 sessions for AlgoBing and ≥ 5 for Club, with at least one gap day and one inside day. The data goes into the fitter JSON (`--template`); for AlgoBing, use the new template from work item 12. No script source is copied, opened or decompiled.

#### 12.10.3 Fitter and data results (this revision)

- `python scripts/reverse_engineer_elephant_club.py --self-test` → `SELF-TEST PASS: recovered exact 1m_close +/- 1.618 * 1m_range (+/- 0.382 * 1m_range) with MAE=0.0`. This is a pipeline check only: it recovers the formula it planted.
- **No real observation file exists in the repo** (searched for the template keys `first_1m` / `prev_days` / `zones`; only the script, the Rust tests and `primitives.py` match). So no vendor formula has been fitted from real chart data yet.
- Synthetic AlgoBing-H1 sessions (6 sessions on a ~24,000 price) fed to the fitter: best analytical model MAE 2.6–2.9 points; best one-sided percentile model MAE 0.94–2.2. The 10-feature ridge fit reports MAE 0.03–0.63, but that is overfit, not a recovery. **The current fitter cannot represent H1, H2 or a session-open anchor.** Work item 12 fixes this.

### 12.11 Ambiguity register (each item has a binding default)

| Id | Open question | Default (binding until settled) | Alternatives kept selectable |
| :--- | :--- | :--- | :--- |
| A1 | AB percentile distribution | `SignedPooled` (H1), boxes P25–P35 / P63–P74 | `PerSideSymmetric` (H2), `PerSideAsymmetricLegacy` (H3) |
| A2 | Percentile method | nearest-rank | linear |
| A3 | AB lookback | 20 trading sessions, ready at ≥ 5 | 5..250 |
| A4 | Zero excursions | kept as 0 in `X` | drop zeros |
| A5 | AB box minimum width | `max(2·tick, 0.05 × median range)` | 0..0.5 |
| A6 | AB weekly/monthly session anchor | period open | — |
| A7 | Club anchor/scale/multipliers | `Close`, `MaxRangeAtr`, 1.618 / 2.618, half-width 0.382 | `Pdhl1m`, `Percentile1m`, `ClubPctEnvelope`, fitter output |
| A8 | Club band overlap | shrink the half-width to keep `min_sep = 2·tick` | — |
| A9 | Blue Line | session VWAP of typical price (TWAP at T0) | ee2 variants B–E |
| A10 | Entry fill | next bar open | signal close (parity), AlgoBing stop-entry |
| A11 | Bias thresholds | `abs(S) ≥ 3` and `≥ 30%` of available weight; flip after 2 bars | — |
| A12 | Counter-direction trades | only `E1` with strength ≥ 70 and bias confidence < 60; full exit at T1 | disable |
| A13 | Sweep parameters | `K = 3`, `pen_min 0.05`, `pen_max 1.0`, `break_close 0.35` ATR | — |
| A14 | Stop buffer | rolling p90 sweep depth, TF defaults 1D 0.45 / 15m 0.60 / 5m 0.80 / 1m 0.80 | fixed ATR multiple |
| A15 | Probation | 1 bar, 0.35 ATR, hard stop 0.50 ATR beyond soft | `Close`, `Touch` |
| A16 | Too-wide R | skip above 2.0 ATR | wait for a deeper entry (not implemented) |
| A17 | Exits | 50 / 25 / 25 at 3R / 4R / 5R; breakeven after T1; 2.0·ATR chandelier | mammoth 40 / 35 / 25 at 3R / 5R / 7R |
| A18 | Time stop | 6 bars, MFE < 0.5R | off |
| A19 | Windows | entries 09:20–14:30, square-off 15:15 | vendor 09:15–14:30 / 15:10 |
| A20 | OI thresholds | futures intraday ±0.5% / EOD ±2%; option wall ±5% of strike OI | — |
| A21 | Delivery thresholds | 1.5 × SMA20 for `DELIV_PER` and `DELIV_QTY`; CLV ±0.3 | — |
| A22 | Mid-month rule | context flag only, weight 0 | weight 1 |
| A23 | Swing pivots | fractal 2/2, confirmed at `pivot + 2` | 3/3 |
| A24 | Cluster merge tolerance | 0.15 ATR | — |
| A25 | Tick size | instrument master (0.05 only in tests) | — |
| A26 | Long and short on the same bar | `NO_TRADE{CONFLICT}` | — |
| A27 | Stop and target in the same bar | stop first | — |
| A28 | Option-chain freshness | EOD with `as_of < session_date`; intraday ≤ 15 min old | — |
| A29 | "Session open" with pre-open auction | open of the first regular-session bar (pre-open equilibrium price) | — |

### 12.12 Sources

Public sources were read for descriptions only; no protected source was accessed.

- **AB1** — "Elephant Edge by AlgoBing — Indicator by AlgoBing — TradingView" (invite-only script page, description and release notes Apr 13 / Apr 25 / Dec 8): https://www.tradingview.com/script/wJPE2Cdt-Elephant-Edge-by-AlgoBing/
- **AB2** — AlgoBing, "Elephant Edge Indicator on TradingView" (vendor blog, Hindi/English): https://www.algobing.com/elephant-edge-indicator-tradingview/
- **AB3** — AlgoBing, "Elephant Edge Indicator" (product page): https://www.algobing.com/elephant-edge-indicator/
- **SA1** — "Signal Algo - Elephant Edge" (older listing; page now returns 404; content known only from search-engine snippets): https://in.tradingview.com/script/370K2HAA-Signal-Algo-Elephant-Edge
- **TC1** — TradingCharts community entry "Elephant Edge by AlgoBing": https://tradingcharts.co/community/indicators
- **EC1** — Elephant Club, "Elephant Edge" access page (Version 1 only; operated by Pehchaan Media): https://www.elephantclub.in/elephant-edge
- **EC2** — "Top 3 Scalping Indicators for Options Trading — Full Breakdown & Transcript" (machine transcript summary of a Tanisha Garg video): https://tubesum.app/v/1k-to-1-cr-using-these-3-scalping-indicators-tanishagarg101
- **EC3** — Upsurge.club course "Intraday Trading Strategy Using Elephant Indicator" (outline only): https://www.upsurge.club/course/intraday-trading-strategy-using-elephant-indicator
- **EC4** — "Elephant Edge Indicator Review" (third-party, high level, says the indicator is closed source): https://www.topstockmarketbroker.com/2026/07/elephant-edge-indicator-review-free.html
- **TW1** — TWD Elite, "Elephant Edge V3": https://twdelite.in/
- **LS1** — LuxAlgo, "Session Levels Predictor" (open-source analogue: percentile_nearest_rank of session-extreme distances from the open): https://www.tradingview.com/script/prSbtQRS-Session-Levels-Predictor-LuxAlgo/ and https://www.luxalgo.com/library/indicator/session-levels-predictor/
- **VZ1** — Oliver Velez, "elephant bar" (widely published price-action concept; no single canonical URL used).
- **FO1** — NSE F&O open-interest/price quadrant (long build-up / short covering / short build-up / long unwinding): standard market practice; implemented in the repo's `derivatives_futures` study.
- **Skipped:** a Scribd document "Elephant ED" containing Pine code was not opened, because it may contain proprietary code. The TradingView pages `Mpl8eRbx` and `Cr1dTfdf` returned 404.

### 12.13 Implementation plan (provider-first; ordered)

Rule references: `AGENTS.md` (tiers L0→L6; `make prod` before finishing any Rust turn); gap tracking (a stub means a gap file in the provider repo).

| # | Repo / file | Change | Size |
| :--- | :--- | :--- | :--- |
| 1 | `tantra-core` `src/levels.rs`, `src/signals.rs`, new `src/smart_money.rs` (+ schema/golden bump) | Add `LevelKind` variants (§12.8.3 item 6), `SignalKind::{SweepReclaim, PlusTwoBreakout}`, DTOs `SmartMoneyEvent`, `EvidenceTag`, `DirectionSnapshot`, `NoTradeReason`, `StopInvalidationMode {Touch, Close, SweepShield}`. Run the design-review checklist first; extends core gap 0019 | M |
| 2 | `tantra-market-compute` `pipeline/zones.rs`, `pipeline/types.rs` | `PercentileModel` enum; rework `ElephantZonesExtractor` into the §12.2.1 AlgoBing map (anchor `O_d`, no ATR floors, boxes, `tick_size` input, `ready`). Parametric `ElephantClub1mExtractor` (§12.2.2, `anchor_quality`, non-overlap). Footprint corrections (§12.2.4: distance labels, strict FVG, lifecycle, strength). Tests: TV-1, TV-2, TV-3; properties 2–5 | M |
| 3 | `tantra-market-compute` new `pipeline/liquidity.rs` | Liquidity map (§12.6.1) and sweep detector `F4` emitting `SmartMoneyEvent`. Tests: TV-4; sweep properties | M |
| 4 | `tantra-market-compute` new `pipeline/smart_money.rs` (+ `types.rs` optional inputs `FuturesOiBar`, `DeliveryStat`) | Detectors `F1`, `F3`, `F5`–`F9` with tier gating and `unavailable` reporting. Tests: TV-8, TV-9 | M |
| 5 | `tantra-market-compute` new `pipeline/direction.rs` | `DirectionEngine` (§12.3). Tests: TV-5, property 10 | M |
| 6 | `tantra-market-compute` `pipeline/signals.rs` | `ElephantEdgeSignalEngine` FSM `E1`–`E5` with the direction gate, precedence and `NoTrade` reasons. Reuse `ElephantFootprintSignalFilter` predicates for `E2`/`E3`; extend `EntrySignal`. Tests: TV-7; properties 7 and 11 | L |
| 7 | `tantra-market-compute` `pipeline/stops.rs` | `StopPolicyMode::SweepShield`, §12.6.3 placement (soft/hard, S0 push, R cap, hard-stop sizing), 3R/4R/5R ladder, MFE time stop, session close, new KPIs (§12.6.5), A/B/C runner. Tests: TV-6; properties 8–9 | M |
| 8 | `tantra-market-compute` `pipeline/kernel.rs` | Wire profiles `ab_parity` / `club_parity` / `fused` into `StrategyLoopKernel`. `LoopEvalRequest` gains optional `anchor_bars_1m`, `tick_size`, `futures_oi`, `delivery` (empty means degraded, never fake data) | S |
| 9 | `tantra-data` | Ingest NSE `sec_bhavdata_full` delivery fields and F&O bhavcopy futures OI into lakehouse views behind ports. File a data gap if deferred | M |
| 10 | `tantra-runtime` (`strategy_loop.rs`, `strategy_runner.rs`, OpenAPI) | Request fields (`profile`, `stop_mode`, `targets_r`, `bias_threshold`, …), `elephant_edge_v5` mode, regenerate `schema/openapi.v2.json` and the UI types. Run one api-rest test binary at a time | M |
| 11 | `tantra-strategies` `sdk/primitives.py`, `strategies/elephant_edge.py`, `ee_club_v2/ee2_bias.py`, `ee2_zones.py`, `ee_club_v2.pine` | Python mirror of items 2–7. Fix the `ee2_bias` PDH/PDL sign bug; nearest-rank percentiles; port TV-1 to TV-9 as pytest goldens | M |
| 12 | `scripts/reverse_engineer_elephant_club.py` | Add an AlgoBing mode (session-open anchor; H1/H2/H3 × `N` × method; fits each level line, not centres). Use Decimal or exact rational checks. Refuse the ridge fit when `sessions < features + 2`. Add an AlgoBing `--template`. Fix the circular self-test with a planted-H1 case | S |
| 13 | `tantra-docs` `strategies/elephant-edge/*.md`, `tantra-strategies/tantra_library/concepts/elephant-zones.md` | Update the formulas to §12; link this spec | S |

**Order:**
1. Item 1 (core contracts).
2. Items 2 → 3 → 4 → 5 → 7 → 6 → 8 (market-compute; stops before the FSM so `E*` tests can assert stops).
3. Item 9 (data) can run in parallel with item 4, since item 4 runs degraded without it.
4. Item 10 (runtime).
5. Item 11 (Python), separately.
6. Items 12 and 13 at any time.

**Gaps.** Extend `tantra-market` gap 0026 (SweepShield, separated zones) or file a new market gap for liquidity, direction and smart-money detectors. `tantra-core` 0019 covers the contracts. File a `tantra-data` gap for delivery and futures-OI history.
