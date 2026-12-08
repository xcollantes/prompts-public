# SEC EDGAR XBRL API — Reference

> Session-hardened notes for programmatic extraction of 10-K financials via EDGAR.
> Discovered 2026-05-26 while wiring `build_dcf.py` to `data.sec.gov`.

---

## Endpoint

```
GET https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json
```
- `cik` must be **zero-padded to 10 digits** (e.g., `0000789019` for Microsoft)
- **No API key** — but strict rate-limiting and required `User-Agent`
- Returns a JSON blob keyed by taxonomy (`us-gaap`, `ifrs-full`, etc.), then by concept, then by units, then by fiscal-period values

---

## Required Headers

```python
headers = {"User-Agent": "your-email@example.com"}
```
- The email is **not validated** — just tracked for rate-limiting enforcement
- Omitting it returns **403 Forbidden** with a plain-text HTML block (not JSON)
- A bot-like UA string (e.g., `python-requests/2.x`) also triggers 403

---

## Rate Limiting

- Approximately **10 requests per second** sustained is safe
- Exceeding that returns **429 Too Many Requests** with a redirect to a Cloudflare challenge page
- The script implements exponential backoff (`1s`, `2s`, `4s`, `8s`) after any non-200
- **Recommendation:** add a 200ms sleep between sequential requests if batch-fetching multiple companies

---

## Response Structure

```json
{
  "cik": 789019,
  "entityName": "MICROSOFT CORP",
  "facts": {
    "us-gaap": {
      "RevenueFromContractWithCustomerExcludingAssessedTax": {
        "label": "Revenue from Contract with Customer, Excluding Assessed Tax",
        "description": "...",
        "units": {
          "USD": [
            {"end": "2023-06-30", "val": 211915000000, "form": "10-K", "fy": 2023, "fp": "FY"},
            ...
          ]
        }
      }
    }
  }
}
```

### Key fields per fact
| Field | Meaning |
|---|---|
| `end` | Fiscal period end date (`YYYY-MM-DD`) |
| `val` | Raw numeric value ( **not** in millions — divide by 1e6 for display ) |
| `form` | Filing form type (`10-K`, `10-Q`, `8-K`, etc.) |
| `fy` | Fiscal year |
| `fp` | Fiscal period (`FY` = full year, `Q1`/`Q2`/`Q3` = quarterly) |

---

## Filtering for Annuals Only

Always filter the `USD` array to `form == "10-K"` and `fp == "FY"`.
- The same tag appears for quarterly filings (`10-Q`) — mixing them gives nonsensical revenue
- Some tags also appear in `8-K` or `S-1` filings; 10-K is the canonical annual

**Implementation pattern:**
```python
items = tag_data["units"]["USD"]
annuals = [x for x in items if x.get("form") == "10-K" and x.get("fp") == "FY"]
annuals_sorted = sorted(annuals, key=lambda x: x["end"])[-5:]  # last 5 years
```

---

## The XBRL Tag Mines

US-GAAP XBRL is a mess. SEC filers use inconsistent, deprecated, and overlapping tags. The following fallback chains were empirically discovered by iterating on real 10-Ks (MSFT, AAPL, TSLA, AMZN, META, GOOG, NVDA).

### Revenue
```
1. RevenueFromContractWithCustomerExcludingAssessedTax
2. Revenues
3. SalesRevenueNet
4. RevenueFromContractWithCustomerIncludingAssessedTax
5. TotalRevenues
6. SalesRevenueServicesNet
```
- **Gotcha:** Some companies report gross revenue including excise taxes via the "IncludingAssessedTax" variant
- **Gotcha:** Some proxies use `TotalRevenues` which may bundle non-core revenue

### Operating Income (EBIT proxy)
```
1. OperatingIncomeLoss
2. NetIncomeLoss + InterestExpense + IncomeTaxExpenseBenefit  (derived)
```
- **Gotcha:** `OperatingIncomeLoss` is the standard tag but hedge funds and SPACs often omit it
- **Gotcha:** If neither exists, derive EBIT from the income statement equation

### Depreciation & Amortization
```
1. DepreciationDepletionAndAmortization
2. DepreciationAndAmortization
3. Depreciation
4. AmortizationOfIntangibleAssets
```
- **Gotcha:** D&A may be buried in cash flow statement tags vs. P&L tags
- **Gotcha:** Some companies combine depreciation and amortization into a single composite tag

### Capital Expenditures
```
1. PaymentsToAcquirePropertyPlantAndEquipment
2. CapitalExpendituresIncurredButNotYetPaid
3. PaymentsToAcquireProductiveAssets
4. PaymentsToAcquireIntangibleAssets
```
- **Gotcha:** `PaymentsToAcquireIntangibleAssets` is *not* the same as CapEx for a DCF
- **Gotcha:** Software companies often capitalize development costs under a different tag; this is not yet mapped

### Net Working Capital Components
```
AccountsReceivableNetCurrent          (AR)
AssetCurrent                          (Inventory / other current assets — use with caution)
InventoryNet                          (Inventory)
AccountsPayableCurrent                (AP)
```

**NWC formula used:**
```
NWC = AR + Inventory - AP
```
- **Gotcha:** Many companies don't report a discrete `InventoryNet` tag (e.g., software, services)
- **Gotcha:** `AssetCurrent` is a catch-all and may contain prepaid expenses or short-term investments
- **Gotcha:** Some companies use `AccountsReceivableNet` vs `AccountsReceivableNetCurrent`; both map to current

### Debt
```
LongTermDebtNoncurrent
ShortTermBorrowings
CurrentPortionOfLongTermDebt
LongTermDebt
```
**Total Debt formula:**
```
Total Debt = LongTermDebtNoncurrent + ShortTermBorrowings + CurrentPortionOfLongTermDebt
           (or LongTermDebt as a fallback that may already include current portion)
```
- **Gotcha:** `LongTermDebt` sometimes already includes the current portion, so adding both double-counts
- **Gotcha:** `ShortTermBorrowings` may include revolving credit draws, not just notes

### Equity
```
StockholdersEquity
StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest
Equity
```
- **Gotcha:** `StockholdersEquity` is the narrow tag; the "Including..." variant adds non-controlling interest
- **Gotcha:** Some financials use `Equity` which is the IFRS-leaning tag even in US-GAAP filings

### Tax
```
IncomeTaxExpenseBenefit  (numerator)
IncomeLossFromContinuingOperationsBeforeIncomeTaxesExcludingEquityInIncomeLossOfAffiliatedCompanies  (denominator)
```
**Effective tax rate:**
```
Tax Rate = IncomeTaxExpenseBenefit / EBT
```
- **Gotcha:** If EBT is zero or negative, the rate becomes undefined; the script falls back to 21% statutory
- **Gotcha:** Some companies report `IncomeTaxesPaidNet` on the cash flow statement — that's the *paid* tax, not the *book* tax; don't use for the DCF tax shield

### Diluted Shares
```
1. WeightedAverageNumberOfDilutedSharesOutstanding
2. CommonStockSharesOutstanding
```
- **Gotcha:** `WeightedAverageNumberOfDilutedSharesOutstanding` is the correct denominator for per-share valuation; `CommonStockSharesOutstanding` is a point-in-time count and may not reflect options/RSUs
- **Gotcha:** Some companies only report basic shares; diluted may need to be derived from footnote data (not yet implemented)

---

## Missing Data Handling

When a tag is entirely absent from a company:
1. Try the entire fallback chain
2. If all fail, return `None`
3. The script prints a warning: `<TAG> not found — using default/derived value`
4. The DCF still runs, relying on defaults (e.g., 21% tax rate, 4% cost of debt, 1.0 beta)

**This means the DCF is robust to incomplete filings** but the user should be warned that assumptions are synthetic.

---

## Currency & Units

EDGAR XBRL values are in the **native reporting currency** (usually USD for US filers, but CAD, EUR, GBP for ADRs).
- The `units` key tells you: `"USD"`, `"USD/shares"`, etc.
- Values are **raw integers** (e.g., `211915000000` for $211.9B)
- Always divide by `1e6` for spreadsheet display in "millions"
- **No inflation adjustment** — the API returns nominal values

---

## Known Edge Cases

### ADRs & Foreign Filers
- ADRs (e.g., Alibaba `BABA`, Taiwan Semi `TSM`) sometimes use **IFRS tags** instead of US-GAAP
- The `facts` object may have an `ifrs-full` top-level key instead of `us-gaap`
- Current script does **not** fallback to IFRS — this is a future enhancement

### Pre-Revenue / Biotech
- Pre-revenue companies have `Revenue` = 0 or absent
- The script handles this gracefully (0 revenue, 0 margins, negative FCF)
- But a DCF on a pre-revenue biotech is **not meaningful** without pipeline probability weighting (not implemented)

### Negative Equity
- Companies with negative book equity (e.g., high buyback programs) produce a negative book-value weight
- The script caps book equity at a small positive value ($1M) to keep WACC finite
- **Better fix:** Use market cap from a real-time API for the equity weight

---

## Testing a Tag Chain

Quick verification against a known company:

```bash
# 1. Get CIK for ticker
curl -s -A "your-email@example.com" \
  "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=MSFT&type=&dateb=&owner=include&count=40&search_text="\
  | grep -oP 'CIK=\K[0-9]+' | head -1

# 2. Fetch company facts
curl -s -A "your-email@example.com" \
  "https://data.sec.gov/api/xbrl/companyfacts/CIK0000789019.json" \
  | jq '.facts["us-gaap"].RevenueFromContractWithCustomerExcludingAssessedTax.units.USD'
```

If the preferred tag is empty, walk the fallback chain.

---

## Related

- `skill_view(name="dcf-model", file_path="scripts/build_dcf.py")` — the script that implements all of the above
- SEC EDGAR API docs: https://www.sec.gov/edgar/sec-api-documentation
