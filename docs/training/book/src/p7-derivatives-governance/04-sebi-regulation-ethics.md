# 7.4 — SEBI Regulatory Ecosystem, Compliance & Professional Ethics

> **Part VII:** Derivatives, Hedging, Research Output & SEBI Governance
> **Focus:** SEBI statutory architecture (SEBI Act 1992, SCRA 1956, Depositories Act 1996), RA/IA/PMS regulations, PIT (UPSI) & PFUTP (front-running/pump-and-dump/finfluencers), disclosures, PMLA KYC/AML, and IFTA/CFA ethical standards
> **PLO:** Navigate India's statutory market perimeter, apply RA/IA/PMS compliance rules and High-Water-Mark fee checks, identify UPSI and market-abuse traps, and enforce fiduciary ethics in real-world scenarios
> **Prerequisites:** [7.3 — Portfolio Hedging & Institutional Research Report Writing](03-hedging-research-reports.md)

## Learning Objectives

- Map India's capital-markets legal foundation (**SEBI Act 1992**, **SCRA 1956**, **Depositories Act 1996**) and distinguish the mandates of **SEBI, RBI, Stock Exchanges, and Clearing Corporations**.
- Differentiate registration, certification (NISM), net-worth, fee-cap, and client-segregation obligations across **Research Analysts (RA)**, **Investment Advisers (IA)**, and **Portfolio Managers (PMS)**.
- Identify **Unpublished Price Sensitive Information (UPSI)** violations under **SEBI PIT Regulations (2015)** and manipulative schemes under **PFUTP Regulations (2003)** including front-running, circular trading, and unregistered finfluencer rules.
- Enforce **Chinese Walls**, mandatory 4-point research disclosures, the ban on guaranteed returns, **PMLA KYC/AML** reporting, and **CFA / IFTA ethical standards**.
- Audit real-world compliance scenarios programmatically using exact `Decimal` rules (blackout windows, High-Water-Mark fees, statutory penalties).

---

## Concept 1: SEBI Statutory Architecture & Market Perimeter

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

A stadium cricket match needs four distinct authorities so the game does not turn into a street brawl:
1. **SEBI (The Governing Board & Referee):** Writes the rulebook (*quasi-legislative*), investigates ball-tampering (*quasi-executive*), and hands out bans and heavy fines (*quasi-judicial*).
2. **RBI (The Central Bank):** Controls the money supply, interest rates, banks, NBFCs, government bonds, and the Rupee's exchange-rate framework.
3. **Stock Exchanges (NSE / BSE / MCX — The Stadium Operators):** Run the matching engines, enforce listing rules, and operate frontline price/volume surveillance.
4. **Clearing Corporations (NCL / ICCL — The Financial Guarantors):** Stand between every buyer and seller via **novation**, holding margins and a **Core Settlement Guarantee Fund (SGF)** so a single broker's bankruptcy never collapses the entire market.

Three foundational Acts of Parliament give this stadium its legal teeth: the **SEBI Act, 1992** (creates SEBI's investor-protection mandate), the **SCRA, 1956** (governs stock exchanges and validates derivatives contracts), and the **Depositories Act, 1996** (eliminated forged paper share certificates by introducing electronic demat accounts at NSDL and CDSL).

### Step 2: Derive the Engine (Statutory Framework & Penalty Math)

```text
Foundational Capital Market Statutes:
  1. SEBI Act, 1992         -> Section 11 (Protect investors, develop & regulate markets)
                               Section 15G (Insider Trading Penalty):
                                 Penalty = max(₹10,00,000, up to max(₹25,00,00,000, 3 × Illegal_Profit))
                                 + Disgorgement of Illegal_Profit + Statutory Interest (e.g., 12% p.a.)
  2. SCRA, 1956             -> Exchange recognition, listing contracts, Section 18A (derivatives legality)
  3. Depositories Act, 1996 -> Dematerialization (NSDL/CDSL), fungibility, electronic title transfer
```

Let's compute the maximum statutory financial exposure under Section 15G for an insider who made `₹12,00,00,000` (₹12 Cr) of unlawful profit and held it for `2` years before disgorgement:

```python
from decimal import Decimal

illegal_profit = Decimal("120000000")
min_statutory_floor = Decimal("250000000")  # ₹25 Cr statutory cap baseline
max_penalty_15g = max(min_statutory_floor, illegal_profit * Decimal("3"))
interest_rate = Decimal("0.12")
years = Decimal("2")
disgorgement_with_interest = illegal_profit * (Decimal("1") + interest_rate * years)
total_outflow = max_penalty_15g + disgorgement_with_interest

print(f"Section 15G Max Penalty (3x profit): ₹{max_penalty_15g:,.2f}")
print(f"Disgorgement + 12% Simple Interest:  ₹{disgorgement_with_interest:,.2f}")
print(f"Total Maximum Financial Liability:   ₹{total_outflow:,.2f}")
```

Exact output:
- `Section 15G Max Penalty (3x profit): ₹360,000,000.00` (₹36 Cr > ₹25 Cr floor!)
- `Disgorgement + 12% Simple Interest:  ₹148,800,000.00` (₹14.88 Cr)
- `Total Maximum Financial Liability:   ₹508,800,000.00` (₹50.88 Cr — over 4.2× the illegal profit, plus market debarment!)

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Regulatory Arbitrage in the Cracks:** Unregistered "dabba trading" (off-exchange bucket shops) and unregulated offshore crypto/CFD platforms lure retail traders with 100x leverage outside SEBI and clearinghouse protection—leaving zero SGF recourse when the operator vanishes.
- **Misjudging Jurisdiction:** Assuming SEBI regulates fixed deposits, bank loans, or spot FX interbank desks (RBI domain) or insurance ULIPs (IRDAI domain) leads to misdirected compliance filings.

---

## Concept 2: SEBI RA, IA & PMS Regulations

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine three different healthcare roles—and why the law refuses to let them blur together:
- **Research Analyst (RA — The Medical Researcher):** Publishes objective public studies on medicines (stocks) for *everyone* to read, without prescribing a custom dose to an individual patient.
- **Investment Adviser (IA — The Fiduciary Doctor):** Examines *one specific patient* (risk profile, age, liquidity, goals) and prescribes a tailored financial plan. Crucially, the doctor is **forbidden** from taking secret kickbacks from pharmacies (**strict client-level segregation of Advisory vs. Distribution**)!
- **Portfolio Manager (PMS — The Surgeon Managing Your Care):** Takes direct discretionary (or non-discretionary) custody of high-net-worth portfolios (`>= ₹50 lakh`) under a formal PMS agreement and charges transparent fees governed by a strict **High-Water-Mark** rule.

### Step 2: Derive the Engine (Regulatory Matrix & High-Water-Mark Decimal Code)

| Dimension | Research Analyst (RA Regs 2014) | Investment Adviser (IA Regs 2013) | Portfolio Manager (PMS Regs 2020) |
| :--- | :--- | :--- | :--- |
| **Core Role** | Publish public research reports / ratings | Personalized financial & asset advice | Manage client portfolios (`>= ₹50L`) |
| **Mandatory NISM** | NISM-Series-XV (Research Analyst) | NISM-Series-X-A & X-B (Investment Adviser) | NISM-Series-XXI-B (Portfolio Managers) |
| **Fiduciary / Conflict Rule** | Trading blackout: **30 days before / 5 days after** report; no contrary trade for 30 days | **Client-level segregation:** cannot earn both advisory fee & distribution commission from same client/family | Direct-plan onboarding mandatory; segregated client demat accounts |
| **Fee / Ticket Guardrail** | Transparent research fees; zero assured returns | AUA mode (`<= 2.5% p.a.`) OR Fixed Fee (`<= ₹1,25,000/yr` family, CPI-indexed under 2024 norms) | Min ticket **₹50,00,000**; Net worth **₹5 Cr**; **High-Water-Mark** for performance fees |

#### High-Water-Mark (HWM) Performance Fee Verification
Under SEBI PMS Regulations, a manager can charge performance fees *only* on incremental returns **above the previous peak net AUM (High-Water-Mark)**—never twice for recovering losses they caused!

```python
from decimal import Decimal

aum = Decimal("10000000")       # ₹1 Cr initial investment
hwm = aum
hurdle_rate = Decimal("0.10")   # 10% annual hurdle
perf_fee_rate = Decimal("0.20") # 20% profit share above hurdle & HWM

annual_returns = [Decimal("0.20"), Decimal("-0.20"), Decimal("0.22")]

for yr, ret in enumerate(annual_returns, start=1):
    gross_aum = aum * (Decimal("1") + ret)
    hurdle_level = aum * (Decimal("1") + hurdle_rate)
    effective_floor = max(hwm, hurdle_level)

    excess = max(gross_aum - effective_floor, Decimal("0"))
    perf_fee = excess * perf_fee_rate
    net_aum = gross_aum - perf_fee
    if net_aum > hwm:
        hwm = net_aum
    aum = net_aum
    print(f"Year {yr}: Gross=₹{gross_aum:,.0f} | Floor=₹{effective_floor:,.0f} | Fee=₹{perf_fee:,.0f} | Net=₹{net_aum:,.0f} | HWM=₹{hwm:,.0f}")
```

Exact output:
- `Year 1: Gross=₹12,000,000 | Floor=₹11,000,000 | Fee=₹200,000 | Net=₹11,800,000 | HWM=₹11,800,000`
- `Year 2: Gross=₹9,440,000 | Floor=₹11,800,000 | Fee=₹0 | Net=₹9,440,000 | HWM=₹11,800,000`
- `Year 3: Gross=₹11,516,800 | Floor=₹11,800,000 | Fee=₹0 | Net=₹11,516,800 | HWM=₹11,800,000` (Even after a `+22%` rebound, Net AUM is still below the ₹1.18 Cr HWM → **₹0 performance fee**!)

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Skipping Risk Profiling ("One-Size-Fits-All" IA Violation):** Recommending a high-beta small-cap or weekly F&O strategy to a 68-year-old retiree without a signed risk tolerance & suitability questionnaire is a direct breach of IA Regulation 16 & 17—even if the client verbally asked for "high returns."
- **Model Portfolio / Copy-Trading Loophole:** Offering paid "model baskets" or automated execution signals to retail subscribers while claiming to be "merely a software tool" triggers enforcement as unregistered IA/RA activity.

---

## Concept 3: SEBI PIT (Insider Trading), PFUTP & Finfluencer Rules

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine playing poker where one player peeks at the next three cards in the dealer's deck—that is **Insider Trading (PIT)**. Now imagine two friends secretly passing chips back and forth across the table while yelling *"Look how hot this seat is!"* so strangers pile in, and then dumping all their worthless chips on the newcomers—that is **Market Manipulation (PFUTP)**.

Markets survive ONLY on trust that the game is fair. If regular investors believe insiders and Telegram pump-and-dump syndicates rig every trade, capital flees and honest companies cannot raise funds to build factories.

### Step 2: Derive the Engine (Rules, Red Lines & Mosaic Theory)

```text
SEBI PIT Regulations (2015) — Insider Trading Red Lines:
  1. UPSI (Unpublished Price Sensitive Information):
     Financial results, dividends, capital-structure changes, M&A/demergers, KMP changes.
  2. Prohibited Acts:
     - Communicating/procuring UPSI (except legitimate purposes logged in Structured Digital Database, SDD).
     - Trading while in possession of UPSI (strict liability—you don't need to prove "use", possession suffices!).
  3. Institutional Controls:
     - Trading Window Closure: Quarter-end until 48 hours after results become public.
     - Contra-Trade Ban: Designated Persons cannot execute an opposite trade within 6 months.

  LEGAL Mosaic Theory  !=  ILLEGAL Tipping:
    Mosaic = Public filings + channel checks + non-material observations pieced into an insight (LEGAL).
    Tipping = Receiving even ONE material non-public fact (e.g., "Q3 EBITDA beat by 18%") (CRIME).
```

#### SEBI PFUTP Regulations (2003) — Five Classic Prohibited Schemes

| Scheme | How It Works | Why It Is Fraudulent |
| :--- | :--- | :--- |
| **Front-Running** | Dealer/analyst trades in personal/mule account *ahead* of a known large institutional order | Steals price impact directly from the client/mutual fund |
| **Circular / Wash Trading** | Synchronized buy/sell orders among connected entities with no real change in beneficial ownership | Fabricates fake volume to lure momentum traders |
| **Pump-and-Dump** | Operators accumulate micro-cap stock, blast bullish SMS/YouTube/Telegram alerts, exit into retail buying | Exploits retail FOMO using deceptive stock hype |
| **Spoofing / Layering** | Placing huge fake limit orders to trick order-book algos, then cancelling milliseconds before fill | Corrupts price discovery and order-book integrity |
| **Unregistered Finfluencer Solicitation** | SEBI 2024 rules bar SEBI-regulated entities from associating with unregistered finfluencers; educators must use `>= 3-month` lagged data | Stops disguised paid promotions and unregulated live tips |

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **The "Accidental Overhear" / WhatsApp Leak Trap:** Suppose a corporate CFO casually texts you an unpublished quarterly margin number on WhatsApp. Even if you did not ask for it, you are now in possession of **UPSI**! Trading the stock (or passing the tip to a friend) immediately makes you an insider under PIT Regulations. Correct protocol: do not trade, do not forward, and immediately notify your Compliance Officer to place the stock on the **Restricted List**.
- **Mule Accounts & Digital Footprints:** Front-runners routinely trade through in-laws' or drivers' accounts. SEBI's Data Lake surveillance maps shared IP addresses, bank fund transfers, call detail records (CDRs), and synchronized timestamps to catch mule networks with high precision.

---

## Concept 4: Conflicts of Interest, Disclosure Norms, PMLA & CFA/IFTA Ethics

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a restaurant critic whose brother owns the restaurant—or worse, whose newspaper sells ₹50 lakh ad contracts to the restaurant! Even if the food truly tastes great, readers deserve a giant neon sign at the top of the review disclosing the relationship. And inside the newspaper, the **ad-sales department** must sit behind a locked brick wall (**Chinese Wall**) so they can never pressure the critic to upgrade a 2-star burger to 5 stars.

### Step 2: Derive the Engine (Disclosures, PMLA & Global Ethical Codes)

#### Mandatory SEBI Research Report Disclosures (RA Reg 19)
Every published research report or public media appearance MUST disclose:
1. **Business & Disciplinary History:** SEBI Registration No., entity details, and any regulatory penalties.
2. **Financial Interest & Ownership:** Whether the RA, firm, or associates hold **1% or more** equity in the subject company (or any financial interest / actual or potential conflict).
3. **Investment Banking Compensation:** Whether the firm received investment banking, merchant banking, or brokerage compensation from the subject company in the past 12 months.
4. **No Assured Returns & Standard Warning:** Explicit statutory warning (*"Investment in securities market are subject to market risks..."*); strict prohibition on claiming **guaranteed or assured returns** in market-linked products.

#### KYC / AML & PMLA (Prevention of Money Laundering Act, 2002)
- **Customer Due Diligence (CDD) & Beneficial Ownership (BO):** Verify identity (PAN, Aadhaar/OVD, in-person/video KYC) and look *through* shell companies/trusts to identify the ultimate natural human controlling `>= 10%` (companies/trusts) or `>= 15%` (partnerships) ownership.
- **Suspicious Transaction Reports (STR):** When client flows lack economic rationale (e.g., sudden cash-linked layering or repeated cross-deals in illiquid penny stocks), the Principal Officer must file an STR with **FIU-IND** within 7 working days—and is strictly forbidden from **"tipping off"** the client.

#### CFA Institute & IFTA Ethical Pillars
- **Priority of Transactions:** Client orders FIRST → Employer orders SECOND → Personal/family orders LAST.
- **Fair Dealing:** Release research rating changes simultaneously to *all* clients—never whisper an upgrade to a VIP client 30 minutes early.
- **Diligence & Reasonable Basis:** Every recommendation (fundamental or technical) must be backed by reproducible, archived research records (retained for **5 years** under SEBI RA/IA rules).
- **Misrepresentation & Plagiarism:** Never cherry-pick backtest windows, present hypothetical backtests as live audited track records, or copy another analyst's chart/model without attribution.

### Step 3: Break the Model (Edge Cases & Real-World Failure Modes)

- **Selective Dissemination ("VIP Early Call"):** An analyst finishes a major downgrade at 8:45 AM and calls two big institutional hedge funds before publishing the note to retail/other clients at 9:15 AM. That violates both **Fair Dealing** (CFA) and SEBI RA Regulation 18 (equal dissemination).
- **Soft-Dollar & Paid-Research Conflicts:** Accepting lavish corporate-sponsored resort trips or issuer-paid fees without prominent disclosure compromises independence and triggers disciplinary action.

---

## Step 4: The Feynman Blank-Page Checkpoint

1. Explain the exact difference between **Mosaic Theory** (legal) and **UPSI Tipping** (illegal) using a concrete example of an Indian auto manufacturer.
2. Why does SEBI mandate **client-level segregation** between Investment Advisory (IA) and Mutual Fund Distribution? What conflict does it eliminate?
3. Walk through why a PMS manager who loses `-20%` in Year 2 and rebounds `+22%` in Year 3 earns **₹0 performance fee** under the High-Water-Mark rule.
4. A friend in your firm's Investment Banking division mentions over coffee that a listed pharma client is announcing a surprise buyout next Tuesday. List the exact three steps you must take (and two things you must NOT do).

### ASCII Compliance Decision Tree: Pre-Trade & Research Publication Gate

```text
                       [PROPOSED TRADE OR RESEARCH REPORT]
                                        |
                +-----------------------+-----------------------+
                v                                               v
      [Do you hold UPSI?]                          [Is this an RA Publication?]
        /            \                                /                    \
      YES             NO                            YES                     NO
       |               |                             |                       |
       v               v                             v                       v
  HARD STOP!      Check Priority &            Check Blackout Window     Verify Client
  - No Trade      Contra-Trade:               (30d pre / 5d post),      Risk Profile,
  - No Tipping    - Client orders first       Chinese Wall clear,       Suitability &
  - Log in SDD    - No front-running          1% holding disclosed,     PMLA KYC/BO
  - Alert CO      - 6M contra-trade OK        No guaranteed returns     before execution
```

---

## Tantra Verification Lab

**Lab Goal:** Build a deterministic `Decimal` **SEBI Compliance & Surveillance Gate** that audits (1) RA 30-day/5-day trading blackout windows, (2) PMS High-Water-Mark fee calculations, and (3) abnormal pre-announcement return spikes (PIT UPSI surveillance alert) using `tantra.quant.returns` and `tantra_examples`. Also review market surveillance patterns in `tantra-examples/examples/08_nifty_options_microstructure.py`.

```python
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from tantra.quant import returns
from tantra_examples import SampleInstruments, synthetic_bars


def check_ra_blackout(trade_date: date, report_date: date, contrary_to_reco: bool) -> tuple[bool, str]:
    delta_days = (trade_date - report_date).days
    if -30 <= delta_days <= 5:
        return False, f"BLOCKED: Inside RA blackout window ({delta_days:+d} days vs report)."
    if 0 < delta_days <= 30 and contrary_to_reco:
        return False, f"BLOCKED: Contrary trade within 30 days post-report ({delta_days:+d}d)."
    return True, f"APPROVED: Outside RA blackout ({delta_days:+d} days)."


def audit_pms_perf_fee(
    start_aum: Decimal, end_gross_aum: Decimal, hwm: Decimal, hurdle: Decimal, fee_pct: Decimal
) -> Decimal:
    floor = max(hwm, start_aum * (Decimal("1") + hurdle))
    excess = max(end_gross_aum - floor, Decimal("0"))
    return (excess * fee_pct).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# 1. Audit RA Blackout Scenarios
rep_dt = date(2026, 6, 15)
for t_dt, contrary in [(date(2026, 6, 1), False), (date(2026, 6, 18), False), (date(2026, 7, 1), True), (date(2026, 7, 25), False)]:
    ok, msg = check_ra_blackout(t_dt, rep_dt, contrary)
    print(f"Trade {t_dt} (contrary={contrary}): {msg}")

# 2. Audit PMS Fee against HWM
fee_due = audit_pms_perf_fee(
    start_aum=Decimal("9440000"),
    end_gross_aum=Decimal("11516800"),
    hwm=Decimal("11800000"),
    hurdle=Decimal("0.10"),
    fee_pct=Decimal("0.20"),
)
print(f"Audited PMS Performance Fee (below HWM): ₹{fee_due}")

# 3. Pre-Announcement Abnormal Return Surveillance Screen
bars = synthetic_bars(SampleInstruments.reliance(), count=30)
rets = [Decimal(str(r)) for r in returns([Decimal(str(b.close)) for b in bars])]
max_abs_ret = max(abs(r) for r in rets)
alert = "FLAG FOR UPSI / PIT REVIEW" if max_abs_ret > Decimal("0.05") else "NORMAL VOLATILITY BAND"
print(f"Surveillance Max Single-Bar Move: {(max_abs_ret * Decimal('100')).quantize(Decimal('0.01'))}% -> {alert}")
```

**Expected Output:**
- `Trade 2026-06-01: BLOCKED: Inside RA blackout window (-14 days vs report).`
- `Trade 2026-06-18: BLOCKED: Inside RA blackout window (+3 days vs report).`
- `Trade 2026-07-01: BLOCKED: Contrary trade within 30 days post-report (+16d).`
- `Trade 2026-07-25: APPROVED: Outside RA blackout (+40 days).`
- `Audited PMS Performance Fee (below HWM): ₹0.00`
- Surveillance alert cleanly flags any abnormal move exceeding the `5.00%` pre-announcement threshold.

**Perturbation Challenge:**
1. Add a `check_pms_ticket(amount: Decimal) -> bool` rule rejecting any PMS onboarding below `Decimal("5000000")` and an IA fee cap check enforcing `<= Decimal("0.025")` of AUA.
2. Add a `check_contra_trade(days_since_prev: int) -> bool` rule enforcing the **6-month (180-day)** PIT contra-trade prohibition for Designated Persons.

**Hand-in Checklist:**
- [ ] All four RA blackout cases pass with zero float literals.
- [ ] PMS High-Water-Mark audit returns `₹0.00` during underwater rebounds.
- [ ] Reviewed `tantra-examples/examples/08_nifty_options_microstructure.py` to understand how abnormal order-flow/spread spikes appear in market data.

---

## Practice Problems

1. **Section 15G Penalty Math:** An insider makes `₹9,00,00,000` (₹9 Cr) in illegal profits trading ahead of an unannounced merger. What is the maximum monetary penalty under SEBI Act Section 15G (excluding disgorgement and interest)?
2. **RA Trading Window:** A SEBI-registered Research Analyst plans to publish a BUY report on Stock X on **July 15**. Can the analyst buy Stock X for their personal account on **July 2**, or sell existing shares on **July 25**? Explain both dates.
3. **IA Fiduciary Segregation:** An Investment Adviser charges a client `₹75,000/year` in advisory fees and simultaneously earns a `1.0%` trail commission from an AMC by placing that same client into Regular-plan mutual funds. Identify the exact violation and the compliant fix.
4. **PMS High-Water-Mark:** A client invests `₹50,00,000` in a PMS (hurdle `8%`, performance fee `20%`, no fixed fee). Year 1 ends at `₹60,00,000`. Year 2 falls to `₹52,00,000`. Year 3 rises to `₹62,00,000`. Compute the exact performance fee and net AUM at the end of each year.
5. **PIT vs. Mosaic Theory:** Classify each as **LEGAL (Mosaic)** or **ILLEGAL (UPSI/PFUTP)**:
   - (a) Counting trucks leaving a cement plant from a public highway and buying the stock.
   - (b) A mutual fund dealer buying a stock in his brother's account 10 minutes before executing a ₹200 Cr fund buy order.
   - (c) Buying shares after an old college friend who works in the target company's finance team reveals unreleased Q4 profit numbers.

### Solutions

1. `3 × ₹9 Cr = ₹27 Cr`, which exceeds the `₹25 Cr` statutory threshold. Maximum Section 15G penalty = **₹27,00,00,000** (plus disgorgement of ₹9 Cr and interest).
2. **July 2:** **PROHIBITED** (within 30 days *prior* to publication on July 15). **July 25:** **PROHIBITED** (10 days after a BUY report — selling is a *contrary trade* within the 30-day post-publication window).
3. Violates SEBI IA Regulation 22 (**client-level segregation of Advisory and Distribution**). Fix: Advisory clients MUST be onboarded strictly into **Direct Plans** with zero distribution commission; the adviser cannot collect both advisory fee and distribution commission from the same client/family.
4. - **Year 1:** Hurdle = `50,00,000 × 1.08 = ₹54,00,000`. Floor = `max(50L, 54L) = ₹54,00,000`. Excess = `60L - 54L = ₹6,00,000`. Fee = `20% = ₹1,20,000`. Net AUM = `₹58,80,000`; New HWM = `₹58,80,000`.
   - **Year 2:** Gross `₹52,00,000` < HWM `₹58,80,000` → Fee = `₹0`. Net AUM = `₹52,00,000`; HWM remains `₹58,80,000`.
   - **Year 3:** Hurdle = `52,00,000 × 1.08 = ₹56,16,000`. Floor = `max(58,80,000, 56,16,000) = ₹58,80,000`. Excess = `62,00,000 - 58,80,000 = ₹3,20,000`. Fee = `20% = ₹64,000`. Net AUM = `₹61,36,000`; New HWM = `₹61,36,000`.
5. (a) **LEGAL (Mosaic Theory)** — public observation. (b) **ILLEGAL (PFUTP Front-Running)**. (c) **ILLEGAL (PIT Insider Trading on UPSI)**.

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1. Which Act established dematerialization (NSDL/CDSL) in India? | SEBI Act 1992 | SCRA 1956 | Depositories Act 1996 | RBI Act 1934 | **C** |
| 2. What is the minimum client investment for a SEBI-registered PMS? | ₹10 lakh | ₹25 lakh | ₹50 lakh | ₹1 crore | **C** |
| 3. How long after publishing a report is a Research Analyst barred from trading the stock? | 1 day | 5 days (and 30 days contrary) | 60 days | No restriction | **B** |
| 4. Trading ahead of a known large institutional client order is called: | Mosaic Theory | Cash-and-Carry | Front-Running | Spoofing | **C** |
| 5. Under SEBI PIT Regulations, trading windows typically reopen how long after results become public? | Immediately | 48 hours | 15 days | Next quarter | **B** |
| 6. When filing a Suspicious Transaction Report (STR) with FIU-IND under PMLA, you must: | Warn the client first | Never tip off the client | Publish it on X/Twitter | Wait 1 year | **B** |
| 7. Under CFA/IFTA Priority of Transactions, which orders execute FIRST? | Analyst personal orders | Firm proprietary orders | Client orders | Family orders | **C** |

---

## Glossary

- **Chinese Wall (Information Barrier):** Physical, digital, and procedural partition separating sensitive departments (e.g., Investment Banking) from Equity Research and trading desks to prevent UPSI leaks.
- **Disgorgement:** Regulatory order forcing an offender to surrender all unlawful gains (plus statutory interest) made from insider trading or market fraud.
- **Front-Running:** Illegally trading in personal or related accounts ahead of a known material client or institutional order to profit from its anticipated price impact.
- **High-Water-Mark (HWM):** Highest historical net portfolio value on which a manager previously earned a performance fee; prevents double-charging during loss recoveries.
- **Mosaic Theory:** Legal investment analysis combining public information and non-material non-public observations to form a material conclusion.
- **PFUTP Regulations (2003):** SEBI rules prohibiting fraudulent and unfair trade practices including front-running, circular trading, spoofing, and pump-and-dump schemes.
- **PIT Regulations (2015):** SEBI Prohibition of Insider Trading framework governing UPSI handling, trading windows, Structured Digital Databases, and contra-trade bans.
- **PMLA / STR:** Prevention of Money Laundering Act requiring KYC/Beneficial Ownership verification and confidential Suspicious Transaction Reports to FIU-IND.
- **Structured Digital Database (SDD):** Tamper-proof internal audit log mandated by SEBI PIT Regulations to record every person sharing or receiving UPSI with exact timestamps and PAN.
- **UPSI (Unpublished Price Sensitive Information):** Any non-public information relating to a company or its securities that is likely to materially affect its price upon becoming generally available.

---

**Next:** [8.1 — Specialization Capstones (Long-Short PM, Quant, RA, TA & IA)](../p8-capstones-appendices/01-capstone-tracks.md)
