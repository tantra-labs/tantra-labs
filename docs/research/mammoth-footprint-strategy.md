# Mammoth-Footprint (`mammoth_footprint`) — Strategy Guide & Specification

**Status:** Specification / Strategy Guide (design doc; not yet wired into `tantra-strategies` / `tantra-market`)  
**Target Market:** Indian Equity Indices & Weekly/Monthly Index Derivatives (`NIFTY`, `BANKNIFTY`, `FINNIFTY`, `SENSEX`; NSE/BSE IST `09:15–15:30`)  
**Lineage:** Inspired by *Elephant Edge* (Tanisha Garg / Elephant Club) and evolved from the `tantra-labs` Elephant Edge stack (`elephant_edge_v3` in `tantra-strategies/registry.json`, `ee_club_v2`, and `docs/research/elephant-edge-strategy.md`).  
**Execution Model:** Causal, confirmed-bar `Decimal` logic (zero repainting, zero floating-point money/price math, strictly intraday square-off).

---

## 1. Core Philosophy & Non-Negotiable Rules

1. **No Trading in Air — Only Trading in Zone:**
   - Every trade entry must originate **inside or on the active boundary of a clearly separated Zone** (`S2`, `S1`, `R1`, `R2`, or an explicitly qualified Zone-1 breakout transition into Zone-2).
   - Open space ("air") between zones and the dead-air buffer around the **Dynamic Equilibrium (`Eq`) Line** are **strict no-trade corridors**.
2. **Track the Mammoth (Operator / Smart-Money Detection):**
   - Retail traders react late in mid-air; institutional operators leave footprints via **displacement origin bases**, **Option-Chain OI walls & $\Delta\text{OI}$ shifts**, **Dealer Gamma Exposure (GEX)**, **VWAP / Dynamic Eq defense**, and **Futures buildup cycles**.
3. **Retracement / Re-test First — Breakout Only With Institutional Fuel:**
   - **Default (`~80%` of trades):** Wait for price to **retrace / re-test** a separated zone (or a broken-and-flipped Zone 1) and confirm with one of the 4 candle patterns.
   - **Conditional ("Sometimes"):** Enter on a **breakout of Zone 1 (`R1` or `S1`) to ride toward Zone 2 (`R2` or `S2`) in the same direction**, permitted **only** when momentum, option-chain $\Delta\text{OI}$, GEX, and zone-to-zone headroom gates all align.
4. **Zone-Native Stop-Loss (No External SL Needed):**
   - **No separate/external ATR stop-loss calculation is required.**
   - **Retracement / Re-test Entry:** The **opposite edge of the entry zone** acts directly as the Stop-Loss (`Z_low` for Longs; `Z_high` for Shorts).
   - **Zone-1 → Zone-2 Breakout Entry:** The **whole broken Zone 1 acts as the Stop-Loss** (`R1_low` for an upward `R1 → R2` breakout; `S1_high` for a downward `S1 → S2` breakout).

---

## 2. Dynamic Equilibrium (`Eq`) Line

The **Dynamic Eq Line** ($\text{Eq}_t$) tracks live intraday institutional fair value and replaces static midlines. It resets every IST session at `09:15:00` and updates strictly on confirmed bar closes (generalizing the causal Blue Line concept in `ee_club_v2/ee2_midline.py`).

### 2.1 Formula (Causal)
$$\text{Eq}_t = w_v \cdot \text{VWAP}_t + w_o \cdot \text{Eq}_{\text{anchor}} + w_m \cdot \text{MidZone}_t$$

Where:
- $\text{VWAP}_t$: Session cumulative volume-weighted average typical price $\frac{\sum \text{TP}_i \cdot V_i}{\sum V_i}$, where $\text{TP}_i = \frac{H_i + L_i + C_i}{3}$. *(For cash index feeds lacking native volume, use futures/ETF proxy volume such as `NIFTYBEES`/index futures, or fall back to equal-weighted typical price $\text{TWAP}_t$.)*
- $\text{Eq}_{\text{anchor}}$: `09:16` 1-minute candle close (or 15-minute Opening Range midpoint once `09:30` closes).
- $\text{MidZone}_t$: $\frac{R_{1,\text{low}} + S_{1,\text{high}}}{2}$ (inner corridor midpoint between the nearest separated supply and demand zones).
- **Default Weights (`vwap_core`):** $w_v = 0.70$, $w_o = 0.15$, $w_m = 0.15$.

### 2.2 Slope & Dead-Air Buffer
- **Slope:** $\text{EqSlope}_t = \text{Eq}_t - \text{Eq}_{t-5}$ (measured over 5 confirmed bars).
- **Eq Dead-Air Buffer:**
  $$\text{EqBand}_t = [\text{Eq}_t - \delta_{\text{eq}},\ \text{Eq}_t + \delta_{\text{eq}}], \quad \delta_{\text{eq}} = 0.35 \times \text{ATR}_{14}$$
  Entries inside $\text{EqBand}_t$ are blocked unless $\text{Eq}_t$ physically overlaps a validated `S1`/`R1` zone (tagged `CONTESTED_EQ`, requiring elevated operator score).

### 2.3 Directional & Lifecycle Role of `Eq`
| Price Location vs. $\text{Eq}_t$ | $\text{EqSlope}_t$ | Permitted Bias | Role in Active Trades |
| :--- | :--- | :--- | :--- |
| $C_t > \text{Eq}_t + \delta_{\text{eq}}$ | $\ge 0$ | **BULL** | Retest longs at `S1` / flipped `R1`; gated `R1 → R2` breakouts; `Eq` acts as trailing floor. |
| $C_t < \text{Eq}_t - \delta_{\text{eq}}$ | $\le 0$ | **BEAR** | Retest shorts at `R1` / flipped `S1`; gated `S1 → R2`/`S2` breakouts; `Eq` acts as trailing ceiling. |
| Inside $[\text{Eq}_t \pm \delta_{\text{eq}}]$ | Flat | **NO TRADE (Air/Chop)** | Triggers early scratch if an open trade stalls across `Eq` under the 6-candle rule. |
| Extended at `R2` / `S2` | Counter-trend | **Counter-Trend Fade** *(only with `+GEX` + heavy OI wall defense)* | **`Eq` acts as the magnet / first partial milestone** en route to `3R`. |

---

## 3. Clearly Separated Zones (`S2`, `S1`, `Eq`, `R1`, `R2`)

To guarantee **"no trading in air"** and prevent messy overlapping zones, every trading session maintains **strictly separated supply and demand bands** with enforced air gaps between tiers.

```text
  =========================================  R2 = [R2_low, R2_high]   Extreme Supply / Call OI Wall 2
       --- Air Gap >= min_sep ---            (No-Trade Air unless R1 -> R2 Breakout Active)
  =========================================  R1 = [R1_low, R1_high]   Primary Supply / Call OI Wall 1
       --- Air Gap >= min_sep/2 ---          (No-Trade Air)
  ············ Dynamic Eq ± δ_eq ··········  Eq Band                  Intraday Equilibrium / Chop Guard
       --- Air Gap >= min_sep/2 ---          (No-Trade Air)
  =========================================  S1 = [S1_low, S1_high]   Primary Demand / Put OI Wall 1
       --- Air Gap >= min_sep ---            (No-Trade Air unless S1 -> S2 Breakout Active)
  =========================================  S2 = [S2_low, S2_high]   Extreme Demand / Put OI Wall 2
```

### 3.1 Candidate Zone Sources (Confluence Scoring `0–5`)
Zones are synthesized from up to 5 institutional inputs (a zone must score $\ge 2$ to be tradeable, and $\ge 3$ for full size):
1. **Elephant Footprint Origin (`+2`):** 1–3 bar consolidation base immediately preceding an institutional displacement move ($\ge 1.35 \times \text{ATR}_{14}$) with an unmitigated Fair Value Gap (FVG).
2. **Option-Chain OI Wall (`+2`):** Top-2 Call OI strikes above spot (`R1_oi`, `R2_oi`) and Top-2 Put OI strikes below spot (`S1_oi`, `S2_oi`) from the nearest weekly/monthly expiry, snapped within $\le 1 \times \text{strike\_step}$ (`50` NIFTY / `100` BANKNIFTY / `50` FINNIFTY / `100` SENSEX).
3. **Prior-Day Institutional Levels (`+1`):** PDH, PDL, PDC, or prior session high-volume footprint cluster.
4. **15m ORB / Opening Anchor (`+1`):** 15-minute Opening Range High/Low or `09:16` 1m anchor projection.
5. **Research Tab Probability / Straddle Boundary (`+1`):** `option_lab` ATM straddle implied bounds or `returns` empirical probability percentiles.

### 3.2 Zone Thickness, Sweep-Envelope Calibration & Separation Invariants
- **Zone Thickness ($w_Z$) — Sweep-Resilient Bounds:** Defined by the origin base (wick-inclusive) and **calibrated to empirical sweep depths** from the Research Tab's `StopHuntBufferPanel` (`p75–p90` penetration quantiles) plus the strike's option-premium dealer cushion:
  $$w_Z \in [0.40 \times \text{ATR}_{14},\ 0.90 \times \text{ATR}_{14}]$$
  - **Why this matters without an external SL:** Because the **zone's opposite edge IS the stop-loss**, drawing a thin candle-body box (`< 0.30 × ATR`) puts your stop directly inside the dealer sweep pocket. Expanding the outer zone edge to cover the **wick extreme + `p75–p90` sweep depth** (or OI-wall premium cushion) keeps the zone-edge SL safely beyond routine retail stop-hunts while preserving crisp `1R` geometry.
- **Minimum Separation ($\text{min\_sep}$):**
  $$\text{min\_sep} = \max(0.75 \times \text{ATR}_{14},\ 0.50 \times \text{strike\_step})$$
- **Strict Non-Overlap Rules:**
  1. **Same-Side Merge:** If two same-side candidate zones overlap or are separated by less than $\text{min\_sep}$, **merge** them into the higher-confluence band (preferring the active OI wall + unmitigated footprint) rather than drawing two cluttered adjacent zones.
  2. **Tier Ordering:**
     - $S_{2,\text{high}} + \text{min\_sep} \le S_{1,\text{low}}$
     - $S_{1,\text{high}} + 0.5 \cdot \text{min\_sep} \le \text{Eq}_t - \delta_{\text{eq}}$ *(if breached, tag `S1` as `CONTESTED_EQ`)*
     - $R_{1,\text{low}} - 0.5 \cdot \text{min\_sep} \ge \text{Eq}_t + \delta_{\text{eq}}$ *(if breached, tag `R1` as `CONTESTED_EQ`)*
     - $R_{1,\text{high}} + \text{min\_sep} \le R_{2,\text{low}}$

### 3.3 Zone Lifecycle State Machine
- `FRESH`: Unvisited since creation (highest probability for first-touch retracement).
- `TESTED`: Reacted once and held; valid for one additional re-test if OI wall / Eq still supports it.
- `BROKEN_FLIPPED`: A **Slash** or **Engulfing** candle closes decisively beyond the outer edge ($C_t > R_{1,\text{high}}$ or $C_t < S_{1,\text{low}}$).
  - Unlocks **Mode B (Zone-1 → Zone-2 Breakout)** if all 5 breakout gates pass, OR turns `R1` into support (for a pullback re-test) / `S1` into resistance.
- `EXHAUSTED`: Mitigated $\ge 2$ times or invalidated across its back edge; removed from active entry eligibility.

---

## 4. Operator Detection & Research Tab Integration

**Mammoth-Footprint** consumes the studies already computed in the platform's Research Tab (`EXPERIMENTAL_STUDY_TABS` in `tantra-ui-web/src/lib/experimental-analysis-client.ts`):

| Research Tab Study | Metrics Consumed | Role in Mammoth-Footprint |
| :--- | :--- | :--- |
| **`derivatives_options`** | Smart OI S/R walls, `PE − CE` difference, Net Dealer GEX & Gamma Flip, ATM Straddle & Theta Decay, IV Skew, OI Triggers | Snaps `S1/S2/R1/R2` to live OI walls; `+GEX` enforces mean-reversion/retest bias; `-GEX` unlocks Zone-1 → Zone-2 breakout runners; $\Delta\text{OI} < 0$ confirms short-covering fuel. |
| **`derivatives_futures`** | 4-phase F&O buildup (`Long Buildup`, `Short Covering`, `Short Buildup`, `Long Unwinding`), Basis/Carry, 50-day OI cycle | Validates operator directional intent (blocks long breakouts during `Short Buildup` / `Long Unwinding`). |
| **`option_lab`** | ATM straddle implied range vs. realized Probability-Based Levels, IV skew | Calibrates expected daily expansion (`R2`/`S2` ceiling) and filters low-expansion theta-bleed days. |
| **`intraday` & `gaps`** | 15m/1h intraday range heatmaps, Time-of-High / Time-of-Low windows, Overnight gap-fill probability | Weights entries toward high-expansion IST windows (`09:25–11:15`, `13:30–14:45`); boosts `Eq` magnet target on high gap-fill days. |
| **`returns` & `forecasting`** | 6-state Markov matrix, percentiles, conditional quantile fan | Flags stretched Markov tail states so late trend moves favor retracement entries over chasing `R2`/`S2`. |
| **`outliers` & `StopHuntBufferPanel`** | Wald survivability scatter & historical sweep-excursion ATR quantiles | Calibrates healthy **zone thickness ($w_Z$)** and **zone separation ($\text{min\_sep}$)** from empirical index sweep depths—keeping the zone's own edge resilient without adding an extra external SL. |

### Operator Direction Score (`0–100`, Trade Gate $\ge 60$)
1. **Dynamic `Eq` Alignment (`+25`):** Price cleanly outside $\text{EqBand}_t$ in trade direction with matching `EqSlope`.
2. **OI & Futures Flow (`+30`):** Defending OI wall ($\Delta\text{OI} \ge 0$ at retest) or unwinding opposing OI ($\Delta\text{OI} < 0$ at breakout) + aligned Futures buildup / `PE−CE` tilt.
3. **Zone Confluence (`+25`):** Active zone confluence score $\ge 3$ and state `FRESH` or `BROKEN_FLIPPED`.
4. **GEX & Volatility Fit (`+20`):** GEX regime matches mode (`+GEX` for retests, `-GEX` for breakouts) and volatility is active (`ADX >= 18` or `ATR_14 >= 0.8 × ATR_20d`).

---

## 5. Four Candle Patterns — Entry & Exit Grammar

Let bar range $R_b = H_b - L_b$ ($R_b > 0$), body $B_b = |C_b - O_b|$, upper wick $U_b = H_b - \max(O_b, C_b)$, and lower wick $L_{\text{wick}} = \min(O_b, C_b) - L_b$.  
Every pattern is evaluated **strictly on candle close** and **only when the candle interacts with an active Zone** (pierces or closes within `zone_touch_tol = 0.15 × ATR_14` of a zone boundary).

### 5.1 Mathematical Definitions

1. **Doji (`PAT_DOJI`):**
   - $B_b / R_b \le 0.15$ (or $\le 0.18$ with $R_b \ge 0.60 \times \text{ATR}_{14}$).
   - Signals **equilibrium / liquidity absorption / pause** at a zone boundary.
2. **Pinbar (`PAT_PINBAR_BULL` / `PAT_PINBAR_BEAR`):**
   - Body ratio $B_b / R_b \le 0.33$.
   - **Bull Pinbar:** $L_{\text{wick}} \ge 2.0 \times B_b$, $L_{\text{wick}} / R_b \ge 0.55$, close in top $40\%$ of bar ($C_b \ge L_b + 0.60 R_b$), and $L_b$ sweeps into `S1`/`S2` (or flipped `R1`).
   - **Bear Pinbar:** $U_b \ge 2.0 \times B_b$, $U_b / R_b \ge 0.55$, close in bottom $40\%$ of bar ($C_b \le L_b + 0.40 R_b$), and $H_b$ sweeps into `R1`/`R2` (or flipped `S1`).
3. **Engulfing (`PAT_ENGULFING_BULL` / `PAT_ENGULFING_BEAR`):**
   - **Bull Engulfing:** Prior bar bearish ($C_{t-1} < O_{t-1}$), current bar bullish ($C_t > O_t$), $B_t \ge 1.15 \times B_{t-1}$, current body engulfs prior body ($O_t \le C_{t-1}$ and $C_t \ge O_{t-1}$ within tick tolerance), closes in top $30\%$ of $R_t$, with volume $\ge 1.10 \times \text{SMA}_{20}(\text{Vol})$ (when volume feed exists).
   - **Bear Engulfing:** Mirror bearish structure.
4. **Slash (`PAT_SLASH_BULL` / `PAT_SLASH_BEAR`):**
   - Institutional momentum slice (Marubozu / Elephant expansion candle):
     - $R_b \ge 1.25 \times \text{ATR}_{14}$
     - $B_b / R_b \ge 0.65$
     - Opposing wick $\le 0.15 \times R_b$ (`Slash Bull` closes in top $15\%$ of $R_b$; `Slash Bear` closes in bottom $15\%$ of $R_b$)
     - Volume $\ge 1.35 \times \text{SMA}_{20}(\text{Vol})$ (when volume feed exists).

### 5.2 Entry vs. Exit Matrix

| Candle Pattern | **Entry Role** (At Active Zone Only) | **Exit / Position-Management Role** (While Holding a Trade) |
| :--- | :--- | :--- |
| **Doji** | **Confirmation-Gated Only (Never Blind Entry):** Marks absorption at `S1/S2` or `R1/R2`. Enter **only on the next bar** if it closes beyond the Doji extreme in trade direction ($C_{t+1} > H_{\text{doji}}$ for Long; $C_{t+1} < L_{\text{doji}}$ for Short) while still inside/at the zone. | **Warning / Tightening / Early Partial:** If a Doji prints inside an opposing zone (`R1/R2` for Long, `S1/S2` for Short) after $\ge +2.0R$ unrealized gain, **tighten SL to the Doji extreme** (`L_doji` / `H_doji`) or book `25–50%` early. |
| **Pinbar** | **Primary Retracement / Re-test Trigger:** Captures retail stop-sweep + smart-money rejection back out of the zone. *(Never triggers Zone-1 breakouts.)* | **Runner Exit / Partial Lock:** An opposing Pinbar rejecting from `R1/R2` (for Long) or `S1/S2` (for Short) closes `50–100%` of remaining runner immediately. |
| **Engulfing** | **High-Conviction Retracement / Flip Re-test OR Zone-1 Breakout Trigger:** Valid both for bounces off `S1/S2/R1/R2` and decisive Zone-1 breakouts. | **Hard Exit:** An opposing Engulfing at any zone or at the `Eq` line closes `100%` of remaining open size at bar close. |
| **Slash (Bull/Bear)** | **Aggressive Re-test Bounce OR Primary Zone-1 → Zone-2 Breakout Trigger:** Slicing off `S1/R1` or breaking through `R1/S1` toward `R2/S2`. *(Guard: skip if the Slash already consumed $>60\%$ of the distance to the next zone; wait for pullback instead.)* | **Climax Take-Profit or Immediate Reversal Exit:** An **opposing Slash** exits `100%` immediately. A **same-direction climax Slash** piercing `5R/7R` or `R2/S2` OI wall books `T2/T3` into liquidity. |

---

## 6. Entry Modes: Post-Sweep Retracement Primary & Conditional Zone-1 Breakout

### Mode A — Post-Sweep Retracement / Re-test Entry (**Default / Primary**)
To avoid becoming exit liquidity for operator stop-hunts, Mode A separates **arrival/sweep** from **entry**:
1. **Sweep-First / Reclaim Rule (`post_sweep_reclaim = true`):**
   - **Never place blind limit orders at the inner zone edge** on the first touch.
   - Treat the initial dip below `S1_low`/`S2_low` (or poke above `R1_high`/`R2_high`) as **Phase 1 (Stop-Flush)** rather than an entry or immediate failure.
   - Enter **Phase 2 (Reclaim)** only when a confirmed bar **closes back inside the zone or beyond the trigger extreme** (`Pinbar` sweeping outside `Z` and closing inside, `Engulfing` reclaiming `Z`, `Slash`, or `Doji + Next-Bar Reclaim`). Because retail stops have *already* been flushed, your opposite-edge SL sits behind a **cleared liquidity pool**.
2. **Deep-Zone Entry Preference:** Prefer entries occurring in the **mid-to-outer half of the zone** (closer to `S1_low` for Long / `R1_high` for Short) or immediately post-sweep; this cuts `1R` width by `~30–40%` and pulls `3R/5R/7R` targets closer.
3. **Anti-Trap Pre-Entry Filters (Skip Operator Bait):**
   - **OI-Bleeding Filter (`derivatives_options`):** Do **not** buy `S1` if Put OI at `S1` is actively unwinding ($\Delta\text{OI}_{\text{PE}} \ll 0$) while Call OI builds overhead—that signals a **bull trap** about to cascade to `S2`. Wait for `S2`. (Mirror check on `R1` shorts.)
   - **Retail-Spike Time Blackout (`intraday` & `outliers`):** Block fresh entries during `09:15–09:25 IST` (opening auction wash), `14:45+ IST` (expiry-day pin whipsaws), and `±3 bars` around scheduled RBI/macro event releases.
   - **No-Air & R:R Pre-Check:** Must stay outside `EqBand_t` (unless `CONTESTED_EQ` override) with $\ge 1.5 \times 1R$ room to the nearest opposing zone.

### Mode B — Zone-1 Breakout → Zone-2 Continuation (**Conditional / "Sometimes"**)
Allowed **only** to enter on a breakout of **Zone 1** (`R1` upward toward `R2`, or `S1` downward toward `S2`) in the same direction when **all 6 gates pass**:
1. **Candle Requirement:** Must be a **Bull/Bear Slash** or **Engulfing** closing decisively outside Zone 1 ($C_t > R_{1,\text{high}}$ for Long; $C_t < S_{1,\text{low}}$ for Short).
2. **Hold / Fuel Proof:** Either **Plus-Two hold** (next 1–2 bars hold outside Zone 1 without closing back inside) **OR** immediate **short-covering $\Delta\text{OI}$ fuel** ($\Delta\text{OI}_{\text{CE}} < 0$ on `R1` break; $\Delta\text{OI}_{\text{PE}} < 0$ on `S1` break) — prevents buying false breakout bull-traps into defending Call writers.
3. **Zone-2 Headroom ($\ge 2.5R$):** Distance from breakout entry to Zone-2 inner edge (`R2_low` or `S2_high`) must be $\ge 2.5 \times 1R$.
4. **GEX & Wall Check:** Net dealer GEX is **Negative or Near-Flip** (`GEX <= 0`) and opposing writers are **not** aggressively reinforcing the broken strike ($\Delta\text{OI} \le 0$).
5. **Expiry-Afternoon Pin Guard:** Disabled after `13:30 IST` on weekly index expiry days if net `GEX > 0` (`option_lab` / `derivatives_options`).
6. **Time Gate:** Trigger occurs between `09:30` and `14:15 IST`.

---

## 7. Stop-Loss Policy: Zone-Edge, Whole-Zone & Anti-Stop-Hunt Shield

**Mammoth-Footprint does not require a separate ATR or arbitrary point stop-loss.** The zone structure itself is the Stop-Loss, hardened against operator stop-hunts through **Sweep-Shield Invalidation**:

```text
  MODE A: POST-SWEEP RETRACEMENT ENTRY (Long inside S1)
  ────────────────────────────────────────────────────
    [ S1_high ]
    [   S1    ]  <── Enter AFTER sweep/reclaim inside S1 (Pinbar / Engulfing / Slash / Doji+1)
    [ S1_low  ]  <── STOP-LOSS = Opposite Edge of Entry Zone (S1_low)
                     (Evaluated on underlying spot/futures Sweep-Shield Close, NOT option LTP wick!)

  MODE B: ZONE-1 BREAKOUT TO ZONE-2 (Long R1 -> R2)
  ────────────────────────────────────────────────────
    [ R2_low  ]      Target / Next Zone (R2)
        ▲
        │            Breakout Entry (Slash / Engulfing above R1_high + Plus-2 / ΔOI < 0)
    [ R1_high ]  ──┐
    [   R1    ]    ├─ WHOLE ZONE 1 ACTS AS STOP-LOSS (1R = Entry - R1_low)
    [ R1_low  ]  ──┘ <── STOP-LOSS = Back Edge of Whole Broken Zone 1 (R1_low)
```

### Exact Stop-Loss & Anti-Hunt Rules
1. **Retracement / Re-test Entry (Inside Zone $Z = [Z_{\text{low}}, Z_{\text{high}}]$):**
   - **Long:** $\text{SL} = Z_{\text{low}}$ (the zone's lower/opposite edge).
   - **Short:** $\text{SL} = Z_{\text{high}}$ (the zone's upper/opposite edge).
   - **Unit Risk ($1R$):** $|\text{Entry} - \text{SL}|$.
2. **Zone-1 → Zone-2 Breakout Entry (Across Whole Zone 1):**
   - **Upward Breakout (`R1 → R2`):** The **entire `R1` zone** acts as the stop cushion; **$\text{SL} = R_{1,\text{low}}$** (invalidated only if price fails back across the entire `R1` zone through `R1_low`).
   - **Downward Breakout (`S1 → S2`):** The **entire `S1` zone** acts as the stop cushion; **$\text{SL} = S_{1,\text{high}}$** (invalidated only if price fails back across the entire `S1` zone through `S1_high`).
   - **Unit Risk ($1R$):** $|\text{Breakout Entry} - \text{Back Edge of Whole Zone 1}|$.
3. **Sweep-Shield Invalidation (`edge_invalidation_mode = "sweep_shield"`):**
   - **Never stop out on intrabar wicks or option-LTP spread spikes:** Stop checks run strictly on the **underlying index spot/futures confirmed bar close** (not noisy CE/PE option bid-ask ticks).
   - **Immediate Exit (No Probation) if ANY of:**
     - An **opposing `Slash` or `Engulfing`** closes beyond `SL`, **OR**
     - Price closes beyond `SL` by $\ge 0.35 \times \text{ATR}_{14}$ (or breaches `SL` by $\ge 0.50 \times \text{ATR}_{14}$ intrabar — emergency hard circuit), **OR**
     - Volume $\ge 1.35 \times \text{SMA}_{20}(\text{Vol})$ with opposing $\Delta\text{OI}$ confirmation.
   - **1-Bar Sweep Probation (Escaping Mild Stop-Hunts):** If a bar closes beyond `SL` by **$< 0.35 \times \text{ATR}_{14}$** on **light/average volume** without an opposing `Slash`/`Engulfing`:
     - **Hold for 1 confirmation bar** (probation).
     - If the **next bar reclaims back inside the zone** ($\ge Z_{\text{low}}$ for Long; $\le Z_{\text{high}}$ for Short), the poke was an operator stop-hunt—stay in the trade (and optionally record the reclaimed sweep as a reinforced floor/ceiling).
     - If the **next bar also closes beyond `SL`** (2 consecutive closes outside `SL`), exit immediately at market.
4. **Sanity Risk Guard:** Position sizing scales inversely with `1R` (`qty_lots = floor(risk_budget / (1R * lot_size))`), keeping rupee risk identical regardless of zone width. If $1R > 2.0 \times \text{ATR}_{14}$, wait for a deeper pullback closer to the stop edge before entering.

---

## 8. Anti-Stop-Hunt Optimization Summary (Why Operator Traps Fail Against This Spec)

| Common Operator Trap | Old Vulnerability | Mammoth-Footprint Defense |
| :--- | :--- | :--- |
| **1. First-Touch Stop Flush** | Entering on the first touch of `S1`/`R1` with stops right under `S1_low`/`R1_high`. | **Post-Sweep Reclaim (§6):** Wait for the sweep first; enter only on the reclaim candle *after* retail stops have been flushed. |
| **2. Thin-Zone Wick Poke** | Narrow candle-body zones get pierced by routine `0.25–0.45 × ATR` dealer hedging sweeps. | **Sweep-Envelope Zone Bounds (§3.2):** Zone width calibrated to `StopHuntBufferPanel` `p75–p90` sweep depth + option-premium cushion (`0.40–0.90 × ATR`). |
| **3. 1-Bar Fake Close Beyond Edge** | Single 5-pt close beyond `S1_low` triggers exit right before a sharp V-reversal. | **Sweep-Shield 1-Bar Probation (§7.3):** Mild, low-volume close pokes (`< 0.35 × ATR`) require a 2nd confirming close (while heavy `Slash`/volume breaks exit instantly). |
| **4. Option-Chart Spread Spike** | Placing stops on CE/PE option LTP gets clipped when market makers widen spreads on a 5-pt index spike. | **Underlying Spot/Futures Trigger (§7.3):** All zone edges and `Sweep-Shield` invalidations track the liquid underlying index/futures close. |
| **5. Unwinding "Fake Wall" Support** | Buying `S1` when Put writers are actually fleeing ($\Delta\text{OI}_{\text{PE}} \ll 0$). | **OI-Bleeding & GEX Trap Gate (§6):** Blocks `S1`/`R1` fades when writers unwind, and blocks `R1` breakouts into `+GEX` / rising Call OI walls. |

---

## 9. Partial Entry & Partial Exit Ladder (`3R`, `5R`, `7R`)

### 9.1 Partial Entry (Sweep-Aware 2-Tranche Scaling, Capped at `1.0×` Trade Risk Budget)
- **Tranche `E1` (`60%` of target position — Core Entry):**
  - Entered on the primary **Mode A Post-Sweep Retracement/Re-test** trigger (or qualified **Mode B Zone-1 Breakout**).
- **Tranche `E2` (`40%` of target position — Confirmation Add-On):**
  - Added **only if `E1` is already profitable ($\ge +0.5R$)** and price produces a secondary confirmation:
    1. Shallow re-test of the **Dynamic `Eq` line** or **`BROKEN_FLIPPED` Zone 1** with a valid `Pinbar`/`Engulfing`/`Slash` in the same direction, **OR**
    2. Clean **Zone-1 → Zone-2 `Slash` acceleration** with short-covering $\Delta\text{OI} < 0$ and $\ge 3R$ space to `R2`/`S2`.
  - When `E2` fills, move the combined stop-loss to the **newer flipped zone edge / `E1` breakeven** so **total combined rupee risk never exceeds the initial `1R` budget**.
  - If `E2` never triggers, `E1` simply completes the exit ladder at `60%` size.

### 9.2 Partial Exit Ladder (`3R` / `5R` / `7R`) & Protective Rules

| Exit Trigger | Size Closed | Stop-Loss / Trailing Update | Notes |
| :--- | :---: | :--- | :--- |
| **T1 — `+3.0R` Reached** | **40%** of open position | Move SL on remaining `60%` to **Breakeven + costs (`+0.15R`)** *(or flipped Zone-1 edge, whichever is tighter)* | Base intraday payout locked. |
| **T2 — `+5.0R` Reached** | **35%** of initial position | Trail remaining `25%` using **Dynamic `Eq`** or **previous broken zone edge / pattern extreme** | Often aligns with `R2`/`S2` OI wall or `option_lab` straddle bound. |
| **T3 — `+7.0R` Reached** | **25%** (Full close) | Close final runner into tail extension / climax Slash | Captured on `-GEX` short-covering trend sessions. |
| **4-Pattern Exit Signal** | `50%` or `100%` | **Opposing `Engulfing` / `Slash`** $\to$ close `100%`; **Opposing `Pinbar` / `Doji` at Zone** $\to$ tighten SL to pattern extreme or book `50%` | Active operator reversal defense. |
| **6-Candle Stagnation** | `100%` | If after **6 bars** (`30m` on `5m`) MFE $< +0.75R$ and price hovers inside `EqBand_t` $\to$ scratch exit | Protects option buyers against theta decay. |
| **Session Square-Off** | `100%` | Hard intraday exit at **`15:10–15:15 IST`** | Zero overnight gap exposure. |

---

## 10. Summary Parameter Reference (Proposed `mammoth_footprint` Spec)

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `timeframe` | `"5m"` | Execution timeframe (`"1m"` or `"5m"`). |
| `eq_weights` | `0.70 / 0.15 / 0.15` | Blend of `VWAP` / `09:16 or ORB anchor` / `Inner MidZone`. |
| `eq_dead_air_atr` | `"0.35"` | Half-width $\delta_{\text{eq}}$ around `Eq` blocking air chop. |
| `zone_width_atr_bounds` | `"0.40–0.90"` | Sweep-resilient zone thickness bounds calibrated via `StopHuntBufferPanel` (`p75–p90`). |
| `min_zone_sep_atr` | `"0.75"` | Minimum separation (`min_sep`) enforced between adjacent zones. |
| `min_operator_score` | `60` | `0–100` gate combining `Eq`, OI/$\Delta\text{OI}$, Zone Confluence, GEX/Futures. |
| `post_sweep_reclaim` | `true` | Require sweep-and-reclaim confirmation instead of blind first-touch limit orders. |
| `allow_zone1_breakout` | `true` | Enables gated Mode B (`R1 → R2` / `S1 → S2`) continuations ("sometimes" rule). |
| `min_breakout_headroom_r` | `"2.5"` | Minimum distance in `R` from Zone-1 breakout to Zone-2. |
| `edge_invalidation_mode` | `"sweep_shield"` | `"sweep_shield"` (1-bar mild-poke probation, instant exit on Slash/Engulfing/deep breach), `"close"`, or `"touch"`. |
| `sweep_probation_max_atr` | `"0.35"` | Max excursion beyond `SL` eligible for 1-bar Sweep-Shield probation (hard circuit at `0.50 × ATR`). |
| `entry_split` | `"60/40"` | `E1` core / `E2` confirmation add-on split. |
| `exit_ladder_r` | `"3R:40% / 5R:35% / 7R:25%"` | Asymmetric partial take-profit ladder. |
| `stagnation_bars` | `6` | Bars allowed before scratching stagnant chop trades. |
| `entry_window_ist` | `"09:25–14:30"` | Mode A window (`"09:30–14:15"` for Mode B breakouts; blocks `09:15–09:25` wash & `14:45+` expiry pin); hard exit `"15:10"`. |
