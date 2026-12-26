# 3.1 — The Three Financial Statements, Annual Reports & Forensic Red Flags

> **Part III: Fundamental Analysis, Valuation & Financial Modeling** | **Focus:** Accounting Intuition, Financial Statement Linkages, Annual Reports & Forensic Detection  
> **Program Learning Outcome (PLO):** Read any corporate financial filing as a cash-conversion engine, reconcile the three statements to the paisa, evaluate competitive moats and governance, and flag earnings manipulation before capital is committed.  
> **Prerequisites:** [2.3 — Bonds Deep Dive: Pricing, YTM, Duration, Convexity, Yield Curves & Credit](../p2-macro/03-bonds-yields-duration-convexity.md) and [2.4 — Cross-Asset Intermarket Transmission & The Four Macro Regimes](../p2-macro/04-cross-asset-regimes.md)

## Learning Objectives

By the end of this chapter, you will be able to:

1. Read an **Income Statement** from top-line revenue down to normalized Profit After Tax (PAT), separating recurring operating earnings from one-off accounting noise.
2. Decode a **Balance Sheet** as a point-in-time capital snapshot (`Assets = Liabilities + Equity`), isolating operating working capital, net debt, and tangible net worth.
3. Reconcile the **Cash-Flow Statement** (CFO, CFI, CFF) back to the Income Statement and Balance Sheet to prove why profit is an accounting opinion while cash is a physical fact.
4. Navigate an **Annual Report**, quarterly filings, and **DRHP/IPO** prospectuses while evaluating business moats (Porter's Five Forces, industry life cycle, CANSLIM, and promoter governance).
5. Run quantitative **forensic accounting screens** to catch premature revenue recognition, ballooning receivables, aggressive expense capitalization, and related-party leakage.

---

## 1. The Income Statement: Profit Is an Accounting Story

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine running a neighborhood filter-coffee stall for one full year. At the end of the year, someone asks: *"How much did you make?"* You do not just hand them your wallet; you tell them a **scorecard story** of the whole year. First, you count every cup sold (**Revenue**). Next, you subtract the cost of coffee beans, milk, and cups (**COGS**) to see what is left (**Gross Profit**). Then you pay rent and your barista (**Operating Expenses**) to get cash operating profit (**EBITDA**). Your espresso machine wears down a bit each year, so you set aside an allowance for wear and tear (**Depreciation**) to get core operating profit (**EBIT**). Finally, you pay bank loan interest (**Interest**) and the government (**Taxes**) to reach what belongs to you (**PAT**).

Crucially, accounting uses the **accrual principle**: you record a sale the day you hand over the coffee on credit, even if the customer promises to pay next month. That makes the Income Statement a *story of economic activity*, not a bank statement.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

The Income Statement waterfall flows strictly top-down:

```text
Revenue (Net Sales)
- Cost of Goods Sold (COGS)
= Gross Profit                       | Gross Margin     = Gross Profit / Revenue
- Operating Expenses (SG&A, R&D)
= EBITDA                             | EBITDA Margin    = EBITDA / Revenue
- Depreciation & Amortization (D&A)
= EBIT (Operating Profit)            | Operating Margin = EBIT / Revenue
- Interest Expense
+ Other Recurring Income
+ Non-Recurring / Exceptional Items
= Profit Before Tax (PBT)
- Income Tax Expense
= Profit After Tax (PAT)             | PAT Margin       = PAT / Revenue
```

Consider **Deccan Precision Engineering Ltd.** (FY25, figures in ₹ Cr). It reported ₹150.00 Cr of PAT, but ₹30.00 Cr of pre-tax profit came from selling a spare plot of land — something a precision-engineering firm cannot repeat every year.

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

revenue = Decimal("1000.00")
cogs = Decimal("580.00")
opex = Decimal("190.00")
da = Decimal("45.00")
interest = Decimal("25.00")
other_recurring = Decimal("10.00")
land_sale_gain = Decimal("30.00")
tax_rate = Decimal("0.25")

gross_profit = revenue - cogs
ebitda = gross_profit - opex
ebit = ebitda - da

reported_pbt = ebit - interest + other_recurring + land_sale_gain
reported_tax = reported_pbt * tax_rate
reported_pat = reported_pbt - reported_tax

core_pbt = ebit - interest + other_recurring
core_tax = core_pbt * tax_rate
core_pat = core_pbt - core_tax

pct = Decimal("100")
inflation_pct = ((reported_pat - core_pat) / core_pat) * pct

print(f"Gross Profit: ₹{q2(gross_profit)} Cr ({q2(gross_profit / revenue * pct)}%)")
print(f"EBITDA:       ₹{q2(ebitda)} Cr ({q2(ebitda / revenue * pct)}%)")
print(f"EBIT:         ₹{q2(ebit)} Cr ({q2(ebit / revenue * pct)}%)")
print(f"Reported PAT: ₹{q2(reported_pat)} Cr ({q2(reported_pat / revenue * pct)}%)")
print(f"Core PAT:     ₹{q2(core_pat)} Cr ({q2(core_pat / revenue * pct)}%)")
print(f"One-Off Inflation of PAT: {q2(inflation_pct)}%")
```

Output:

```text
Gross Profit: ₹420.00 Cr (42.00%)
EBITDA:       ₹230.00 Cr (23.00%)
EBIT:         ₹185.00 Cr (18.50%)
Reported PAT: ₹150.00 Cr (15.00%)
Core PAT:     ₹127.50 Cr (12.75%)
One-Off Inflation of PAT: 17.65%
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Myth: "EBITDA is true cash flow."** Charlie Munger famously called EBITDA *"bullshit earnings."* It ignores interest, taxes, working capital absorption, and real maintenance capital expenditure (machines really do wear out!).
- **Channel stuffing & aggressive revenue recognition:** A company can ship excess inventory to distributors on March 30 with generous 180-day credit terms or side-letters allowing returns. Revenue and PAT jump today, while real end-customer demand is flat.
- **"Recurring non-recurring" charges:** Some companies exclude restructuring costs every single year as "exceptional items" while keeping every one-time gain inside headline earnings. Always read the footnote on "Other Income" and "Exceptional Items."

---

## 2. The Balance Sheet: What You Own vs. Who Funded It

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

If the Income Statement is a **12-month movie**, the Balance Sheet is a **photograph snapped at 11:59 PM on March 31**. Everything inside your coffee shop — cash in the register, coffee beans on the shelf, unpaid customer tabs, and the espresso machine — sits on the left (**Assets**). Everything that *paid* for those items sits on the right: bills owed to milk suppliers and bank loans (**Liabilities**), plus your own invested savings and accumulated profits (**Equity**). Because every rupee of stuff must be paid for by someone, the photograph **must always balance** to zero difference.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

```text
Fundamental Accounting Identity:
    Total Assets = Total Liabilities + Shareholders' Equity

Key Analytical Rearrangements:
    Net Working Capital (Broad)   = Current Assets - Current Liabilities
    Operating Working Capital     = (Receivables + Inventory) - (Payables + Other Operating CL)
    Net Debt                      = (Short-Term Debt + Long-Term Debt) - Cash & Equivalents
    Tangible Net Worth            = Total Equity - Goodwill & Intangibles
```

Let us examine **Deccan Precision Engineering Ltd.'s** FY25 Balance Sheet (₹ Cr):

```python
from decimal import Decimal

# Assets (₹ Cr)
cash = Decimal("120.00")
receivables = Decimal("180.00")
inventory = Decimal("140.00")
net_ppe = Decimal("520.00")
goodwill_intangibles = Decimal("90.00")
cwip = Decimal("50.00")  # Capital Work-in-Progress

current_assets = cash + receivables + inventory
non_current_assets = net_ppe + goodwill_intangibles + cwip
total_assets = current_assets + non_current_assets

# Liabilities & Equity (₹ Cr)
payables = Decimal("110.00")
st_debt = Decimal("60.00")
other_cl = Decimal("30.00")
lt_debt = Decimal("240.00")
dtl = Decimal("20.00")  # Deferred Tax Liability

share_capital = Decimal("100.00")
retained_earnings = Decimal("540.00")

current_liab = payables + st_debt + other_cl
non_current_liab = lt_debt + dtl
total_liab = current_liab + non_current_liab
total_equity = share_capital + retained_earnings

balance_check = total_assets - (total_liab + total_equity)
operating_wc = (receivables + inventory) - (payables + other_cl)
net_debt = (st_debt + lt_debt) - cash
tangible_net_worth = total_equity - goodwill_intangibles

assert balance_check == Decimal("0.00")
print(f"Total Assets:        ₹{total_assets} Cr")
print(f"Total Liab + Equity: ₹{total_liab + total_equity} Cr (Check: {balance_check})")
print(f"Operating WC:        ₹{operating_wc} Cr")
print(f"Net Debt:            ₹{net_debt} Cr")
print(f"Tangible Net Worth:  ₹{tangible_net_worth} Cr")
```

Output:

```text
Total Assets:        ₹1100.00 Cr
Total Liab + Equity: ₹1100.00 Cr (Check: 0.00)
Operating WC:        ₹180.00 Cr
Net Debt:            ₹180.00 Cr
Tangible Net Worth:  ₹550.00 Cr
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Goodwill is not a liquid asset:** Goodwill arises when a company overpays above fair net asset value in an acquisition. In distress, Goodwill can evaporate overnight via an impairment write-down, wiping out book equity.
- **Negative working capital is not always bad:** For a weak manufacturer, negative working capital signals a liquidity crunch. For a dominant FMCG brand (like Hindustan Unilever) or supermarket chain, customers pay in cash today while suppliers wait 60 days — meaning suppliers fund the firm's growth for free!
- **Off-balance-sheet liabilities:** Always inspect the **Contingent Liabilities** footnote (disputed tax demands, corporate guarantees given to subsidiaries, and letters of credit). They do not sit on the Balance Sheet face until they explode.

---

## 3. The Cash-Flow Statement & How All Three Statements Lock Together

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Accounting profit can be sculpted; **bank balance cannot**. The Cash-Flow Statement translates the Income Statement's accrual story back into actual rupees moving in and out of the bank account across three buckets:

1. **CFO (Cash Flow from Operations):** Cash generated by actually selling coffee and collecting money after paying suppliers and staff.
2. **CFI (Cash Flow from Investing):** Cash spent buying new espresso machines (Capex) or received from selling old assets.
3. **CFF (Cash Flow from Financing):** Cash borrowed from or repaid to banks, plus equity raised or dividends paid to owners.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

The three statements form a closed conservation system:

```text
1. Income Statement -> Equity Link:
   Ending Retained Earnings = Beginning Retained Earnings + PAT - Dividends

2. Income Statement & Balance Sheet -> Cash Flow Link (Indirect Method):
   CFO = PAT + Non-Cash Charges (D&A) - Non-Operating Gains
         - ΔReceivables - ΔInventory + ΔPayables

3. Cash Flow -> Balance Sheet Link:
   Ending Cash = Beginning Cash + CFO + CFI + CFF

Rule of Thumb for Working Capital Cash Impact:
   Asset UP   (e.g., Receivables +₹35 Cr)  => Cash OUT (-₹35 Cr)
   Liability UP (e.g., Payables +₹15 Cr)   => Cash IN  (+₹15 Cr)
```

Let us lock Deccan Precision's FY25 Cash-Flow Statement back to its Balance Sheet (Beginning Cash = ₹85.00 Cr, Beginning Retained Earnings = ₹405.00 Cr):

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

beg_cash = Decimal("85.00")
beg_re = Decimal("405.00")

pat = Decimal("150.00")
da = Decimal("45.00")
land_sale_gain = Decimal("30.00")

# Working capital changes (Year-over-Year deltas)
delta_receivables = Decimal("35.00")   # Asset grew -> cash outflow
delta_inventory = Decimal("20.00")     # Asset grew -> cash outflow
delta_payables = Decimal("15.00")      # Liability grew -> cash inflow

cfo = pat + da - land_sale_gain - delta_receivables - delta_inventory + delta_payables

# Investing: Capex outflow, land sale cash proceeds (book cost 15 + gain 30 = 45)
capex = Decimal("95.00")
land_sale_proceeds = Decimal("45.00")
cfi = -capex + land_sale_proceeds

# Financing: Debt repayment and dividends
debt_repaid = Decimal("25.00")
dividends = Decimal("15.00")
cff = -debt_repaid - dividends

net_cash_change = cfo + cfi + cff
end_cash = beg_cash + net_cash_change
end_re = beg_re + pat - dividends
simple_fcf = cfo - capex
cfo_to_core_pat = (cfo / Decimal("127.50")) * Decimal("100")

assert end_cash == Decimal("120.00")  # Matches Balance Sheet Cash
assert end_re == Decimal("540.00")    # Matches Balance Sheet Retained Earnings

print(f"CFO:             ₹{q2(cfo)} Cr")
print(f"CFI:             ₹{q2(cfi)} Cr")
print(f"CFF:             ₹{q2(cff)} Cr")
print(f"Ending Cash:     ₹{q2(end_cash)} Cr (Reconciled to Balance Sheet)")
print(f"Ending RE:       ₹{q2(end_re)} Cr (Reconciled to Balance Sheet)")
print(f"Simple FCF:      ₹{q2(simple_fcf)} Cr")
print(f"CFO / Core PAT:  {q2(cfo_to_core_pat)}%")
```

Output:

```text
CFO:             ₹125.00 Cr
CFI:             ₹-50.00 Cr
CFF:             ₹-40.00 Cr
Ending Cash:     ₹120.00 Cr (Reconciled to Balance Sheet)
Ending RE:       ₹540.00 Cr (Reconciled to Balance Sheet)
Simple FCF:      ₹30.00 Cr
CFO / Core PAT:  98.04%
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Ind AS vs. US GAAP classification traps:** Under Indian Accounting Standards (Ind AS 7), non-financial firms typically place **interest paid** in CFF and **interest/dividends received** in CFI, whereas US GAAP puts interest paid inside CFO. Always adjust before comparing an Indian company's CFO against a US peer!
- **One-year CFO spikes:** A struggling firm can temporarily inflate CFO in Q4 by refusing to pay vendors (stretching payables) and liquidating inventory without restocking. Always check **3-to-5-year cumulative CFO vs. cumulative PAT**.

---

## 4. Annual Reports, DRHP/IPO Filings & Qualitative Moat Analysis

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Numbers tell you *what* happened; the **Annual Report** tells you *why* and *whether it can last*. Reading an Annual Report from front to back is a trap — the glossy first 40 pages are marketing brochures. Professional analysts read **back-to-front**: start with the **Independent Auditor's Report** (did the umpire blow any whistles?), jump to the **Notes to Accounts** (related-party deals, debt covenants, contingencies), read **MD&A** (Management Discussion & Analysis) to check whether management admits mistakes candidly, and compare past promises against today's actuals.

When evaluating a business's staying power, Warren Buffett asks about its **economic moat** — the wide, crocodile-filled ditch protecting its castle from competitors. Michael Porter formalized this via **Five Forces** (Supplier Power, Buyer Power, Threat of New Entrants, Threat of Substitutes, Industry Rivalry), while **Industry Life Cycle** tells you whether the sector is in Introduction, Growth, Shakeout, Maturity, or Decline. William O'Neil's **CANSLIM** checklist bridges fundamentals and market sponsorship (**C**urrent quarterly earnings, **A**nnual earnings growth, **N**ew product/management, **S**upply/demand, **L**eader vs. laggard, **I**nstitutional sponsorship, **M**arket direction).

### Step 2: Derive the Engine (Math & Exact Decimal Code)

When evaluating a **DRHP (Draft Red Herring Prospectus)** for an Indian IPO, always separate **Fresh Issue** (cash entering the company for growth or debt reduction) from **Offer for Sale / OFS** (cash going directly to exiting promoters or PE investors). Similarly, monitor **Promoter Pledging** (promoters mortgaging their shares for personal loans — a margin-call bomb during drawdowns).

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

pre_ipo_shares = Decimal("10.00")       # Crore shares
fresh_issue_shares = Decimal("2.00")    # New shares created
ofs_shares = Decimal("3.00")            # Existing shares sold by promoters/PE
issue_price = Decimal("500.00")         # ₹ per share

fresh_proceeds = fresh_issue_shares * issue_price
ofs_proceeds = ofs_shares * issue_price
total_ipo_size = fresh_proceeds + ofs_proceeds
ofs_pct = (ofs_proceeds / total_ipo_size) * Decimal("100")

post_ipo_shares = pre_ipo_shares + fresh_issue_shares
post_ipo_mcap = post_ipo_shares * issue_price

promoter_shares_post = Decimal("6.00")
promoter_pledged_shares = Decimal("2.40")
promoter_holding_pct = (promoter_shares_post / post_ipo_shares) * Decimal("100")
pledge_pct_of_promoter = (promoter_pledged_shares / promoter_shares_post) * Decimal("100")

print(f"Total IPO Size:     ₹{q2(total_ipo_size)} Cr (Fresh: ₹{q2(fresh_proceeds)} Cr | OFS: {q2(ofs_pct)}%)")
print(f"Post-IPO Shares:    {q2(post_ipo_shares)} Cr | Post-IPO Market Cap: ₹{q2(post_ipo_mcap)} Cr")
print(f"Promoter Holding:   {q2(promoter_holding_pct)}% | Pledged Share of Promoter Stake: {q2(pledge_pct_of_promoter)}%")
```

Output:

```text
Total IPO Size:     ₹2500.00 Cr (Fresh: ₹1000.00 Cr | OFS: 60.00%)
Post-IPO Shares:    12.00 Cr | Post-IPO Market Cap: ₹6000.00 Cr
Promoter Holding:   50.00% | Pledged Share of Promoter Stake: 40.00%
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Quarterly results tunnel vision:** A single quarter's EPS beat driven by lower tax rates or raw-material inventory gains does not build a moat. Compare YoY (same quarter last year) for seasonal businesses and QoQ (sequential) for high-growth tech/services.
- **100% OFS IPOs:** An OFS is not automatically fraudulent (early VCs eventually need exits), but when promoters cash out aggressively right after a sudden, unexplained margin spike in the pre-IPO year, assume the business is being window-dressed for peak valuation.
- **Auditor resignation / CARO remarks:** In India, sudden mid-year resignation of a Big-4 statutory auditor or adverse **CARO (Companies Auditor's Report Order)** remarks on statutory dues and internal controls is an immediate stop-sign — never average down into an auditor resignation.

---

## 5. Forensic Accounting Red Flags: Catching Financial Shenanigans Early

### Step 1: Plain-English Mental Model ("Explain It Like I'm 12")

Imagine a student claiming straight A's while hiding every report card. Financial fraud almost always leaves **Conservation-of-Cash fingerprints**: if a company invents fake sales, the fake revenue inflates PAT on the Income Statement, **cannot** materialize as real cash in the bank, and therefore must pile up somewhere on the Balance Sheet — usually as **ballooning Trade Receivables**, **stale Inventory**, or suspicious **Capital Work-in-Progress / Intangibles**.

### Step 2: Derive the Engine (Math & Exact Decimal Code)

The four highest-signal forensic ratios to run automatically on every stock:

```text
1. Cumulative Cash Conversion  = Sum(3-Yr CFO) / Sum(3-Yr PAT)         [Red Flag: < 70%]
2. Receivables Divergence      = Growth(Receivables) - Growth(Revenue)  [Red Flag: >> 0]
3. Debtor Days (DSO) Jump      = (Receivables / Revenue) * 365
4. Aggressive Capitalization   = Capitalized Dev Cost / PAT             [Red Flag: > 20%]
```

Let us audit **Mirage Infra Ltd.** over 3 years (₹ Cr):

```python
from decimal import Decimal, ROUND_HALF_UP

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

pats = [Decimal("80.00"), Decimal("110.00"), Decimal("150.00")]
cfos = [Decimal("25.00"), Decimal("18.00"), Decimal("12.00")]

cum_pat = sum(pats, Decimal("0"))
cum_cfo = sum(cfos, Decimal("0"))
cash_conv_pct = (cum_cfo / cum_pat) * Decimal("100")

rev_y1, rev_y3 = Decimal("400.00"), Decimal("600.00")
rec_y1, rec_y3 = Decimal("60.00"), Decimal("180.00")

rev_growth_pct = ((rev_y3 - rev_y1) / rev_y1) * Decimal("100")
rec_growth_pct = ((rec_y3 - rec_y1) / rec_y1) * Decimal("100")

dso_y1 = (rec_y1 / rev_y1) * Decimal("365")
dso_y3 = (rec_y3 / rev_y3) * Decimal("365")

# Aggressive capitalization check: ₹45 Cr of routine expenses capitalized to Balance Sheet
cap_expense = Decimal("45.00")
tax_rate = Decimal("0.25")
pat_hit = cap_expense * (Decimal("1") - tax_rate)
adjusted_y3_pat = pats[-1] - pat_hit
pat_overstatement_pct = (pat_hit / pats[-1]) * Decimal("100")

print(f"3-Yr Cum CFO / PAT:     {q2(cash_conv_pct)}%  [RED FLAG < 70%]")
print(f"Revenue Growth (Y1-Y3): {q2(rev_growth_pct)}% | Receivables Growth: {q2(rec_growth_pct)}%")
print(f"DSO Jump:               {q2(dso_y1)} days -> {q2(dso_y3)} days")
print(f"Capitalization Impact:  Adjusted Y3 PAT = ₹{q2(adjusted_y3_pat)} Cr (-{q2(pat_overstatement_pct)}%)")
```

Output:

```text
3-Yr Cum CFO / PAT:     16.18%  [RED FLAG < 70%]
Revenue Growth (Y1-Y3): 50.00% | Receivables Growth: 200.00%
DSO Jump:               54.75 days -> 109.50 days
Capitalization Impact:  Adjusted Y3 PAT = ₹116.25 Cr (-22.50%)
```

### Step 3: Break the Model (Edge Cases & Retail Myths)

- **Related-Party Transactions (RPTs):** Selling goods at a discount to a promoter-owned private firm, paying bloated royalties to a family entity, or extending unsecured "loans & advances" to promoter group companies siphons minority shareholder wealth legally in plain sight inside Note 35+.
- **Frequent depreciation-policy changes:** Extending the useful life of factory machinery from 10 years to 20 years instantly halves annual Depreciation and boosts EBIT and PAT without generating a single extra rupee of cash.
- **High cash + high debt simultaneously:** If a company sits on ₹500 Cr of "cash & bank balances" earning 2% while paying 11% on ₹400 Cr of loans, question whether that cash actually exists (the classic Satyam Computers red flag!).

---

## Step 4: The Feynman Blank-Page Checkpoint

Close your notes and explain these four points aloud in plain English:

1. **Why can a company double its PAT for three straight years and still go bankrupt in Year 4?**
2. **Trace what happens across all three financial statements the moment a company buys a ₹100 Cr machine using a bank loan, and one year later records ₹10 Cr of depreciation.**
3. **Why does an increase in Trade Receivables subtract from CFO while an increase in Trade Payables adds to CFO?**
4. **In an IPO DRHP, what is the economic difference between a ₹1,000 Cr Fresh Issue and a ₹1,000 Cr Offer for Sale?**

### Causal Loop: How Cash & Accruals Lock Across the Three Statements

```text
+-----------------------+        PAT - Dividends        +-------------------------+
|   INCOME STATEMENT    | ----------------------------> |      BALANCE SHEET      |
|  Rev -> EBITDA -> PAT |                               | Assets = Liab + Equity  |
+-----------+-----------+                               +------------+------------+
            |                                                        ^
            | Start with PAT,                                        | Ending Cash
            | + D&A, - ΔWC                                           | locks here!
            v                                                        |
+-----------------------+     Net Cash = CFO+CFI+CFF    +------------+------------+
|  CASH-FLOW STATEMENT  | ----------------------------> |  Beginning Cash + ΔCash |
|    CFO + CFI + CFF    |                               +-------------------------+
+-----------------------+
```

---

## Tantra Verification Lab

### Lab Goal

Build an exact-`Decimal` **Forensic Statement Auditor** that reconciles a company's three financial statements, flags cash-conversion and receivable anomalies, and inspects Tantra's built-in fundamental screener catalog (also see `tantra-examples/examples/screening/04_intelligent_investor_screener.py` and `tantra-examples/examples/screening/05_net_net_screener.py`).

```python
from decimal import Decimal, ROUND_HALF_UP
from tantra.screener import load_catalog, MetricCatalog

def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def forensic_audit(
    name: str,
    rev_prev: Decimal,
    rev_curr: Decimal,
    rec_prev: Decimal,
    rec_curr: Decimal,
    cum_pat: Decimal,
    cum_cfo: Decimal,
    pledge_pct: Decimal,
) -> dict[str, object]:
    cfo_pat = (cum_cfo / cum_pat) * Decimal("100")
    rev_g = ((rev_curr - rev_prev) / rev_prev) * Decimal("100")
    rec_g = ((rec_curr - rec_prev) / rec_prev) * Decimal("100")
    flags: list[str] = []
    if cfo_pat < Decimal("70"):
        flags.append("LOW_CASH_CONVERSION")
    if rec_g - rev_g > Decimal("25"):
        flags.append("RECEIVABLES_OUTPACING_SALES")
    if pledge_pct > Decimal("20"):
        flags.append("HIGH_PROMOTER_PLEDGE")
    return {
        "name": name,
        "cfo_to_pat_pct": q2(cfo_pat),
        "rec_vs_rev_gap_pct": q2(rec_g - rev_g),
        "flags": flags,
        "verdict": "PASS" if not flags else "FAIL_FORENSIC",
    }

catalog: MetricCatalog = load_catalog()
print(f"Loaded Tantra Screener MetricCatalog with {len(catalog.metrics)} registered metrics.")

cases = [
    ("Deccan Precision", Decimal("850"), Decimal("1000"), Decimal("145"), Decimal("180"),
     Decimal("340"), Decimal("315"), Decimal("0")),
    ("Mirage Infra", Decimal("400"), Decimal("600"), Decimal("60"), Decimal("180"),
     Decimal("340"), Decimal("55"), Decimal("42")),
]

for row in cases:
    report = forensic_audit(*row)
    print(report)
```

### Expected Output

```text
Loaded Tantra Screener MetricCatalog with <N> registered metrics.
{'name': 'Deccan Precision', 'cfo_to_pat_pct': Decimal('92.65'), 'rec_vs_rev_gap_pct': Decimal('6.49'), 'flags': [], 'verdict': 'PASS'}
{'name': 'Mirage Infra', 'cfo_to_pat_pct': Decimal('16.18'), 'rec_vs_rev_gap_pct': Decimal('150.00'), 'flags': ['LOW_CASH_CONVERSION', 'RECEIVABLES_OUTPACING_SALES', 'HIGH_PROMOTER_PLEDGE'], 'verdict': 'FAIL_FORENSIC'}
```

### Perturbation Challenge

1. Add a fourth forensic rule: **`HIGH_CASH_WITH_HIGH_DEBT`** that flags any firm where `Cash > 40% of Total Debt` AND `Interest Income / Cash < 3.00%` (the Satyam cash-yield sanity check).
2. Run `tantra-examples/examples/screening/04_intelligent_investor_screener.py` and note which balance-sheet safety criteria filter out fragile issuers.

### Hand-in Checklist

- [ ] Verified Balance Sheet identity (`Assets - Liab - Equity == Decimal("0.00")`) with zero floats.
- [ ] Reconciled CFO, CFI, and CFF to Ending Cash and Retained Earnings.
- [ ] Added the cash-yield forensic flag and verified both passing and failing synthetic firms.

---

## Practice Problems

1. **Margin Decomposition:** A firm reports Revenue ₹800 Cr, COGS ₹440 Cr, OpEx ₹160 Cr, D&A ₹40 Cr, Interest ₹20 Cr, and Tax 25%. Compute Gross Margin, EBITDA Margin, EBIT Margin, and PAT.
2. **Working Capital Cash Flow:** Year 1 Receivables are ₹90 Cr, Inventory ₹70 Cr, Payables ₹50 Cr. Year 2 Receivables rise to ₹120 Cr, Inventory falls to ₹55 Cr, Payables rise to ₹65 Cr. Compute the exact net cash impact on CFO.
3. **Balance Sheet Reconciliation:** A firm starts the year with Retained Earnings of ₹300 Cr, earns PAT of ₹95 Cr, pays ₹25 Cr in dividends, and buys back ₹0 of stock. What is Ending Retained Earnings?
4. **IPO Dilution:** A company has 8 Cr pre-IPO shares. Its IPO consists of 2 Cr Fresh Issue shares and 1.5 Cr OFS shares at ₹400/share. Compute post-IPO share count, cash raised by the company, and OFS percentage.
5. **Forensic Capitalization:** A software firm reports PAT of ₹60 Cr (tax rate 25%) while capitalizing ₹20 Cr of routine bug-fixing costs onto its Balance Sheet. What is its true PAT if those costs are expensed immediately?

### Solutions

1. Gross Profit = `800 - 440 = ₹360 Cr` (`45.00%`); EBITDA = `360 - 160 = ₹200 Cr` (`25.00%`); EBIT = `200 - 40 = ₹160 Cr` (`20.00%`); PBT = `160 - 20 = ₹140 Cr`; PAT = `140 * 0.75 = ₹105.00 Cr`.
2. `ΔRec = +30` (cash `-30`), `ΔInv = -15` (cash `+15`), `ΔPay = +15` (cash `+15`). Net CFO impact = `-30 + 15 + 15 = ₹0.00 Cr`.
3. `Ending RE = 300 + 95 - 25 = ₹370.00 Cr`.
4. Post-IPO shares = `8 + 2 = 10.00 Cr` (OFS does not issue new shares). Cash to company = `2 * 400 = ₹800.00 Cr`. Total IPO = `3.5 * 400 = ₹1400.00 Cr`, so OFS % = `600 / 1400 = 42.86%`.
5. Expensing ₹20 Cr lowers PBT by ₹20 Cr and PAT by `20 * (1 - 0.25) = ₹15.00 Cr`. True PAT = `60 - 15 = ₹45.00 Cr` (a `25.00%` drop).

---

## Self-Check Quiz

| Question | A | B | C | D | Answer |
| :--- | :--- | :--- | :--- | :--- | :---: |
| 1. Which statement is a point-in-time snapshot rather than a period flow? | Income Statement | Balance Sheet | Cash-Flow Statement | Statement of Changes in Equity | **B** |
| 2. Under the indirect method, an increase in Trade Receivables: | Increases CFO | Decreases CFO | Increases CFI | Has zero effect on CFO | **B** |
| 3. Which item is excluded from Operating Working Capital? | Trade Receivables | Inventory | Cash & Short-Term Debt | Trade Payables | **C** |
| 4. In an Indian IPO, proceeds from an Offer for Sale (OFS) go to: | The company's Capex fund | Existing selling shareholders | Debt repayment escrow | SEBI investor protection fund | **B** |
| 5. Which is the strongest forensic warning of fake/stuffed revenue? | High Gross Margin | CFO consistently far below PAT | Falling DSO | Zero Goodwill | **B** |
| 6. Extending machinery useful life from 10 to 20 years immediately: | Increases real cash flow | Lowers Depreciation & boosts PAT | Increases Tax paid | Reduces Book Equity | **B** |
| 7. Which section of an Annual Report should a skeptical analyst inspect first? | Chairman's glossy letter | Auditor's Report & Notes | Product photo gallery | CSR awards page | **B** |

---

## Glossary

- **Accrual Accounting:** Recording revenues when earned and expenses when incurred, regardless of when cash changes hands.
- **CFO / CFI / CFF:** Cash Flow from Operating, Investing, and Financing activities — the three pillars of the Cash-Flow Statement.
- **Contingent Liability:** A potential obligation (such as a lawsuit or tax dispute) disclosed in footnotes rather than booked on the Balance Sheet.
- **DRHP (Draft Red Herring Prospectus):** The preliminary SEBI filing detailing an IPO's financials, risk factors, Fresh Issue, and OFS structure.
- **EBITDA:** Earnings Before Interest, Taxes, Depreciation, and Amortization — a rough operating proxy that ignores Capex and working capital.
- **Economic Moat:** Structural competitive advantages (switching costs, network effects, cost scale, brand, regulatory license) protecting high returns.
- **Operating Working Capital:** Core short-term operating capital tied up in receivables and inventory minus trade payables.
- **Promoter Pledging:** Promoters using their company shares as collateral for loans, creating forced-selling risk during price drops.
- **Tangible Net Worth:** Shareholders' equity minus intangible assets and goodwill.

---

**Next:** [3.2 — Ratios, Step-Wise DuPont, ROIC & Earnings Quality](02-ratios-dupont-quality.md)
