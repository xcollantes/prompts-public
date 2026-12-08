#!/usr/bin/env python3
"""
DCF Model Builder — Investment Banking Quality
Fetches 10-K data from SEC EDGAR, builds a full DCF, and writes to Google Sheets via gog.

Usage:
    python build_dcf.py <TICKER> --spreadsheet-id <SHEET_ID> [options]

Example:
    python build_dcf.py AAPL --spreadsheet-id 1aBcD... --beta 1.2 --rf 0.045
"""

import argparse
import json
import math
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime

# ──────────────────────────────────────────────────────────────────────────────
# CONFIG
# ──────────────────────────────────────────────────────────────────────────────
# SEC requires a contact address in the User-Agent.
EDGAR_CONTACT = os.environ.get("SEC_EDGAR_CONTACT", "")
EDGAR_HEADERS = {"User-Agent": EDGAR_CONTACT}

# XBRL tag fallbacks (most → least preferred)
TAG_FALLBACKS = {
    "revenue": [
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "Revenues",
        "SalesRevenueNet",
        "RevenueFromContractWithCustomerIncludingAssessedTax",
        "TotalRevenues",
        "SalesRevenueGoodsNet",
        "SalesRevenueServicesNet",
    ],
    "operating_income": [
        "OperatingIncomeLoss",
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
    ],
    "net_income": [
        "NetIncomeLoss",
        "NetIncomeLossAvailableToCommonStockholdersBasic",
        "ProfitLoss",
    ],
    "depreciation": [
        "DepreciationDepletionAndAmortization",
        "DepreciationAndAmortization",
        "Depreciation",
    ],
    "amortization": ["AmortizationOfIntangibleAssets"],
    "capex": [
        "PaymentsToAcquirePropertyPlantAndEquipment",
        "CapitalExpendituresIncurredButNotYetPaid",
        "PaymentsToAcquireProductiveAssets",
    ],
    "interest_expense": [
        "InterestExpense",
        "InterestExpenseNonoperating",
        "InterestExpenseBorrowings",
    ],
    "tax_expense": ["IncomeTaxExpenseBenefit", "IncomeTaxesPaidNet"],
    "cash": [
        "CashAndCashEquivalentsAtCarryingValue",
        "CashCashEquivalentsAndShortTermInvestments",
        "CashAndCashEquivalents",
    ],
    "total_debt": ["LongTermDebt", "LongTermDebtNoncurrent"],
    "short_term_debt": [
        "ShortTermBorrowings",
        "CurrentPortionOfLongTermDebt",
        "LongTermDebtCurrent",
    ],
    "equity": [
        "StockholdersEquity",
        "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
        "Equity",
    ],
    "shares_diluted": [
        "WeightedAverageNumberOfDilutedSharesOutstanding",
        "WeightedAverageNumberOfShareOutstanding",
        "CommonStockSharesOutstanding",
    ],
    "operating_cf": [
        "NetCashProvidedByUsedInOperatingActivities",
        "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
    ],
    "accounts_receivable": [
        "AccountsReceivableNetCurrent",
        "ReceivablesNetCurrent",
    ],
    "inventory": ["InventoryNet", "Inventory"],
    "accounts_payable": ["AccountsPayableCurrent", "AccountsPayable"],
    "current_assets": ["AssetsCurrent"],
    "current_liabilities": ["LiabilitiesCurrent"],
    "total_assets": ["Assets"],
    "goodwill": ["Goodwill"],
    "intangible_assets": ["IntangibleAssetsNetExcludingGoodwill"],
}


# ──────────────────────────────────────────────────────────────────────────────
# EDGAR HELPERS
# ──────────────────────────────────────────────────────────────────────────────
def fetch_json(url, headers=None, retries=3):
    """Fetch JSON from URL with exponential backoff."""
    headers = headers or {}
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise RuntimeError(f"Failed to fetch {url}: {e}")


def get_cik(ticker):
    """Map ticker → zero-padded CIK."""
    data = fetch_json(
        "https://www.sec.gov/files/company_tickers.json", EDGAR_HEADERS
    )
    for entry in data.values():
        if entry["ticker"].upper() == ticker.upper():
            return str(entry["cik_str"]).zfill(10)
    raise ValueError(f"Ticker {ticker} not found in SEC database")


def get_company_facts(cik):
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
    return fetch_json(url, EDGAR_HEADERS)


def extract_annual(facts, tag_key, max_years=5):
    """Extract the most recent *annual* (10-K) values for a metric."""
    us_gaap = facts.get("facts", {}).get("us-gaap", {})
    tags = TAG_FALLBACKS.get(tag_key, [tag_key])

    for tag in tags:
        if tag not in us_gaap:
            continue
        units = us_gaap[tag].get("units", {})
        unit_key = next(
            (k for k in ["USD", "shares", "pure"] if k in units),
            next(iter(units.keys())) if units else None,
        )
        if not unit_key:
            continue

        vals = [
            v
            for v in units[unit_key]
            if v.get("form") == "10-K" and v.get("fp") == "FY"
        ]
        if not vals:
            # fallback: any 10-K
            vals = [v for v in units[unit_key] if v.get("form") == "10-K"]
        if not vals:
            continue

        # dedupe by fiscal year, keep most recent per fy
        by_fy = {}
        for v in vals:
            fy = v.get("fy")
            if fy is not None:
                if fy not in by_fy or v.get("end", "") > by_fy[fy].get("end", ""):
                    by_fy[fy] = v

        sorted_vals = sorted(by_fy.values(), key=lambda x: x.get("end", ""))
        return sorted_vals[-max_years:] if len(sorted_vals) > max_years else sorted_vals

    return []


def get_vals(facts, tag_key, max_years=5):
    """Return list of (fy, end_date, val) in chronological order."""
    raw = extract_annual(facts, tag_key, max_years)
    return [(r.get("fy"), r.get("end"), r.get("val")) for r in raw]


# ──────────────────────────────────────────────────────────────────────────────
# FINANCIAL ENGINE
# ──────────────────────────────────────────────────────────────────────────────
class DCFModel:
    def __init__(self, ticker, facts, assumptions):
        self.ticker = ticker.upper()
        self.facts = facts
        self.assumptions = assumptions
        self.hist = self._extract()
        self.metrics = self._compute_metrics()
        self.proj = self._project()
        self.wacc = self._wacc()
        self.val = self._value()
        self.sens = self._sensitivity()

    # ── extraction ───────────────────────────────────────────────────────────
    def _extract(self):
        h = {}
        for key in TAG_FALLBACKS.keys():
            h[key] = get_vals(self.facts, key, 5)
        return h

    # ── metrics ──────────────────────────────────────────────────────────────
    def _compute_metrics(self):
        m = {"years": []}
        revs = self.hist.get("revenue", [])
        if revs:
            m["years"] = [fy for fy, _, _ in revs]
        n = len(m["years"])
        if n == 0:
            return m

        def col(key, div=1e6):
            vals = self.hist.get(key, [])
            out = []
            for i in range(n):
                if i < len(vals):
                    v = vals[i][2]
                    out.append(v / div if v is not None else 0)
                else:
                    out.append(0)
            return out

        m["revenue"] = col("revenue")
        m["revenue_growth"] = [
            (m["revenue"][i] - m["revenue"][i - 1]) / m["revenue"][i - 1]
            if i > 0 and m["revenue"][i - 1] != 0
            else 0
            for i in range(n)
        ]

        m["op_income"] = col("operating_income")
        m["net_income"] = col("net_income")
        m["depreciation"] = col("depreciation")
        m["amortization"] = col("amortization")
        m["total_da"] = [
            m["depreciation"][i] + m["amortization"][i] for i in range(n)
        ]
        m["ebitda"] = [
            m["op_income"][i] + m["total_da"][i] for i in range(n)
        ]
        m["ebitda_margin"] = [
            m["ebitda"][i] / m["revenue"][i] if m["revenue"][i] else 0
            for i in range(n)
        ]
        m["ebit_margin"] = [
            m["op_income"][i] / m["revenue"][i] if m["revenue"][i] else 0
            for i in range(n)
        ]

        m["capex"] = col("capex")
        m["capex_pct"] = [
            m["capex"][i] / m["revenue"][i] if m["revenue"][i] else 0
            for i in range(n)
        ]

        m["interest"] = col("interest_expense")
        m["tax"] = col("tax_expense")
        m["tax_rate"] = []
        for i in range(n):
            ebt = m["op_income"][i] - m["interest"][i]
            if ebt > 0 and i < len(m["tax"]) and m["tax"][i] > 0:
                m["tax_rate"].append(min(m["tax"][i] / ebt, 0.5))
            else:
                m["tax_rate"].append(0.21)

        m["cash"] = col("cash")
        m["total_debt"] = col("total_debt")
        m["short_term_debt"] = col("short_term_debt")
        m["combined_debt"] = [
            m["total_debt"][i] + m["short_term_debt"][i] for i in range(n)
        ]
        m["equity"] = col("equity")
        m["shares"] = col("shares_diluted")
        m["op_cf"] = col("operating_cf")

        m["ar"] = col("accounts_receivable")
        m["inv"] = col("inventory")
        m["ap"] = col("accounts_payable")
        m["nwc"] = [
            m["ar"][i] + m["inv"][i] - m["ap"][i] for i in range(n)
        ]
        m["change_nwc"] = [
            m["nwc"][i] - m["nwc"][i - 1] if i > 0 else 0 for i in range(n)
        ]
        m["nwc_pct"] = [
            m["nwc"][i] / m["revenue"][i] if m["revenue"][i] else 0
            for i in range(n)
        ]
        m["da_pct"] = [
            m["total_da"][i] / m["revenue"][i] if m["revenue"][i] else 0
            for i in range(n)
        ]

        return m

    # ── projections ──────────────────────────────────────────────────────────
    def _project(self):
        p = {}
        n = len(self.metrics.get("years", []))
        recent = min(3, n) if n > 0 else 1

        # assumptions
        p["rev_growth"] = self.assumptions.get("rev_growth")
        if p["rev_growth"] is None:
            p["rev_growth"] = (
                sum(self.metrics["revenue_growth"][-recent:]) / recent
                if n >= 2
                else 0.05
            )
        p["rev_growth"] = max(min(p["rev_growth"], 0.30), -0.10)

        p["ebitda_margin"] = self.assumptions.get("ebitda_margin")
        if p["ebitda_margin"] is None:
            p["ebitda_margin"] = (
                sum(self.metrics["ebitda_margin"][-recent:]) / recent
                if n > 0
                else 0.20
            )

        p["da_pct"] = self.assumptions.get("da_pct")
        if p["da_pct"] is None:
            p["da_pct"] = (
                sum(self.metrics["da_pct"][-recent:]) / recent if n > 0 else 0.05
            )

        p["capex_pct"] = self.assumptions.get("capex_pct")
        if p["capex_pct"] is None:
            p["capex_pct"] = (
                sum(self.metrics["capex_pct"][-recent:]) / recent if n > 0 else 0.05
            )

        p["nwc_pct"] = self.assumptions.get("nwc_pct")
        if p["nwc_pct"] is None:
            p["nwc_pct"] = (
                sum(self.metrics["nwc_pct"][-recent:]) / recent if n > 0 else 0.10
            )

        p["tax_rate"] = self.assumptions.get("tax_rate")
        if p["tax_rate"] is None:
            p["tax_rate"] = (
                sum(self.metrics["tax_rate"][-recent:]) / recent if n > 0 else 0.21
            )
        p["terminal_growth"] = self.assumptions.get("terminal_growth", 0.025)

        # 5-year build
        p["years"] = list(range(1, 6))
        last_rev = self.metrics["revenue"][-1] if self.metrics["revenue"] else 1000
        p["revenue"] = [last_rev * (1 + p["rev_growth"]) ** y for y in p["years"]]
        p["ebitda"] = [r * p["ebitda_margin"] for r in p["revenue"]]
        p["da"] = [r * p["da_pct"] for r in p["revenue"]]
        p["ebit"] = [p["ebitda"][i] - p["da"][i] for i in range(5)]
        p["tax"] = [p["ebit"][i] * p["tax_rate"] for i in range(5)]
        p["nopat"] = [p["ebit"][i] - p["tax"][i] for i in range(5)]
        p["capex"] = [r * p["capex_pct"] for r in p["revenue"]]
        p["nwc"] = [r * p["nwc_pct"] for r in p["revenue"]]
        p["change_nwc"] = [
            p["nwc"][i] - (self.metrics["nwc"][-1] if i == 0 else p["nwc"][i - 1])
            for i in range(5)
        ]
        p["fcf"] = [
            p["nopat"][i] + p["da"][i] - p["capex"][i] - p["change_nwc"][i]
            for i in range(5)
        ]
        return p

    # ── WACC ─────────────────────────────────────────────────────────────────
    def _wacc(self):
        w = {}
        w["rf"] = self.assumptions.get("risk_free_rate", 0.045)
        w["beta"] = self.assumptions.get("beta", 1.0)
        w["erp"] = self.assumptions.get("erp", 0.055)
        w["cost_of_equity"] = w["rf"] + w["beta"] * w["erp"]

        n = len(self.metrics.get("years", []))
        if n > 0 and self.metrics["combined_debt"][-1] > 0:
            avg_int = sum(self.metrics["interest"][-min(3, n) :]) / min(3, n)
            w["cost_of_debt"] = avg_int / self.metrics["combined_debt"][-1]
        else:
            w["cost_of_debt"] = 0.04
        w["tax_rate"] = self.proj["tax_rate"]
        w["after_tax_cod"] = w["cost_of_debt"] * (1 - w["tax_rate"])

        eq = self.metrics["equity"][-1] if self.metrics["equity"] else 0
        debt = self.metrics["combined_debt"][-1] if self.metrics["combined_debt"] else 0
        if eq <= 0:
            eq = debt
        total = eq + debt
        if total > 0:
            w["eq_weight"] = eq / total
            w["debt_weight"] = debt / total
        else:
            w["eq_weight"] = 0.5
            w["debt_weight"] = 0.5

        w["wacc"] = w["eq_weight"] * w["cost_of_equity"] + w["debt_weight"] * w["after_tax_cod"]
        return w

    # ── valuation ────────────────────────────────────────────────────────────
    def _value(self):
        v = {}
        v["pv_fcf"] = [
            self.proj["fcf"][i] / (1 + self.wacc["wacc"]) ** (i + 1) for i in range(5)
        ]
        v["sum_pv_fcf"] = sum(v["pv_fcf"])
        terminal_fcf = self.proj["fcf"][-1] * (1 + self.proj["terminal_growth"])
        v["terminal_value"] = terminal_fcf / (self.wacc["wacc"] - self.proj["terminal_growth"])
        v["pv_terminal"] = v["terminal_value"] / (1 + self.wacc["wacc"]) ** 5
        v["enterprise_value"] = v["sum_pv_fcf"] + v["pv_terminal"]

        cash = self.metrics["cash"][-1] if self.metrics["cash"] else 0
        debt = self.metrics["combined_debt"][-1] if self.metrics["combined_debt"] else 0
        v["net_debt"] = debt - cash
        v["equity_value"] = v["enterprise_value"] - v["net_debt"]
        v["shares"] = self.metrics["shares"][-1] if self.metrics["shares"] else 1000
        v["implied_price"] = v["equity_value"] / v["shares"] if v["shares"] > 0 else 0
        return v

    # ── sensitivity ──────────────────────────────────────────────────────────
    def _sensitivity(self):
        s = {}
        waccs = [
            self.wacc["wacc"] - 0.02,
            self.wacc["wacc"] - 0.01,
            self.wacc["wacc"],
            self.wacc["wacc"] + 0.01,
            self.wacc["wacc"] + 0.02,
        ]
        growths = [0.01, 0.015, 0.02, 0.025, 0.03]
        s["wacc_labels"] = [f"{w*100:.1f}%" for w in waccs]
        s["growth_labels"] = [f"{g*100:.1f}%" for g in growths]
        s["matrix"] = []
        for w in waccs:
            row = []
            for g in growths:
                if w > g:
                    pv = sum(
                        self.proj["fcf"][i] / (1 + w) ** (i + 1) for i in range(5)
                    )
                    tv = self.proj["fcf"][-1] * (1 + g) / (w - g)
                    pv_tv = tv / (1 + w) ** 5
                    ev = pv + pv_tv
                    eq = ev - self.val["net_debt"]
                    price = eq / self.val["shares"] if self.val["shares"] > 0 else 0
                    row.append(price)
                else:
                    row.append(0)
            s["matrix"].append(row)
        return s


# ──────────────────────────────────────────────────────────────────────────────
# SHEET BUILDER
# ──────────────────────────────────────────────────────────────────────────────
def fmt_num(v, pct=False, curr=False):
    if v is None:
        return ""
    if pct:
        return f"{v*100:.1f}%"
    if curr:
        return f"${v:,.2f}"
    return f"{v:,.1f}"


def build_grid(model):
    """Build a 2-D array representing the entire DCF sheet."""
    g = []
    m = model.metrics
    p = model.proj
    w = model.wacc
    v = model.val
    s = model.sens
    yrs = m.get("years", [])
    n = len(yrs)

    # ── header ───────────────────────────────────────────────────────────────
    g.append([f"DCF Valuation Model — {model.ticker}", "", "", "", "", "", "", "", "", "", ""])
    g.append([f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", "", "", "", "", "", "", "", "", "", ""])
    g.append([""])

    # ── assumptions ──────────────────────────────────────────────────────────
    g.append(["ASSUMPTIONS", "", "", "", "", "", "", "", "", "", ""])
    g.append(["", "Value", "", "", "", "", "", "", "", "", ""])
    g.append(["Risk-Free Rate", fmt_num(w["rf"], pct=True), "", "", "", "", "", "", "", "", ""])
    g.append(["Beta", f"{w['beta']:.2f}", "", "", "", "", "", "", "", "", ""])
    g.append(["Equity Risk Premium", fmt_num(w["erp"], pct=True), "", "", "", "", "", "", "", "", ""])
    g.append(["Cost of Equity", fmt_num(w["cost_of_equity"], pct=True), "", "", "", "", "", "", "", "", ""])
    g.append(["Cost of Debt (Pre-Tax)", fmt_num(w["cost_of_debt"], pct=True), "", "", "", "", "", "", "", "", ""])
    g.append(["Tax Rate", fmt_num(w["tax_rate"], pct=True), "", "", "", "", "", "", "", "", ""])
    g.append(["After-Tax Cost of Debt", fmt_num(w["after_tax_cod"], pct=True), "", "", "", "", "", "", "", "", ""])
    g.append(["Equity Weight", fmt_num(w["eq_weight"], pct=True), "", "", "", "", "", "", "", "", ""])
    g.append(["Debt Weight", fmt_num(w["debt_weight"], pct=True), "", "", "", "", "", "", "", "", ""])
    g.append(["WACC", fmt_num(w["wacc"], pct=True), "", "", "", "", "", "", "", "", ""])
    g.append(["Terminal Growth Rate", fmt_num(p["terminal_growth"], pct=True), "", "", "", "", "", "", "", "", ""])
    g.append([""])

    # ── historicals ──────────────────────────────────────────────────────────
    g.append(["HISTORICAL FINANCIALS ($ in Millions)", "", "", "", "", "", "", "", "", "", ""])
    hdr = [""] + [f"FY{str(y)[-2:]}" for y in yrs] + [""] * (10 - n)
    g.append(hdr)

    def hist_row(label, key, pct=False):
        vals = m.get(key, [])
        return [label] + [fmt_num(v, pct=pct) for v in vals] + [""] * (10 - len(vals))

    g.append(hist_row("Revenue", "revenue"))
    g.append(hist_row("Revenue Growth %", "revenue_growth", pct=True))
    g.append(hist_row("EBITDA", "ebitda"))
    g.append(hist_row("EBITDA Margin %", "ebitda_margin", pct=True))
    g.append(hist_row("D&A", "total_da"))
    g.append(hist_row("EBIT", "op_income"))
    g.append(hist_row("EBIT Margin %", "ebit_margin", pct=True))
    g.append(hist_row("Interest Expense", "interest"))
    g.append(hist_row("Tax Expense", "tax"))
    g.append(hist_row("Net Income", "net_income"))
    g.append(hist_row("CapEx", "capex"))
    g.append(hist_row("Operating Cash Flow", "op_cf"))
    g.append(hist_row("Net Working Capital", "nwc"))
    g.append(hist_row("Change in NWC", "change_nwc"))
    g.append(hist_row("Cash & Equivalents", "cash"))
    g.append(hist_row("Total Debt", "combined_debt"))
    g.append(hist_row("Shareholders' Equity", "equity"))
    g.append(hist_row("Diluted Shares (M)", "shares"))
    g.append([""])

    # ── projections ──────────────────────────────────────────────────────────
    g.append(["PROJECTIONS ($ in Millions)", "", "", "", "", "", "", "", "", "", ""])
    g.append(["", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5", "", "", "", "", ""])

    def proj_row(label, key, pct=False):
        vals = p.get(key, [])
        return [label] + [fmt_num(v, pct=pct) for v in vals] + [""] * (10 - len(vals))

    def proj_row_scalar(label, key, pct=False):
        v = p.get(key, 0)
        return [label] + [fmt_num(v, pct=pct)] * 5 + [""] * 5

    g.append(proj_row_scalar("Revenue Growth %", "rev_growth", pct=True))
    g.append(proj_row("Revenue", "revenue"))
    g.append(proj_row("EBITDA", "ebitda"))
    g.append(proj_row("D&A", "da"))
    g.append(proj_row("EBIT", "ebit"))
    g.append(proj_row("Taxes", "tax"))
    g.append(proj_row("NOPAT", "nopat"))
    g.append(proj_row("CapEx", "capex"))
    g.append(proj_row("Change in NWC", "change_nwc"))
    g.append(proj_row("Unlevered FCF", "fcf"))
    g.append([""])

    # ── DCF valuation ────────────────────────────────────────────────────────
    g.append(["DCF VALUATION ($ in Millions)", "", "", "", "", "", "", "", "", "", ""])
    g.append(["", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5", "Terminal", "", "", "", ""])
    g.append(proj_row("Unlevered FCF", "fcf"))

    pv_factors = [1 / (1 + w["wacc"]) ** (i + 1) for i in range(5)]
    g.append(["PV Factor"] + [f"{x:.4f}" for x in pv_factors] + [""] * 5)
    g.append(["PV of FCF"] + [fmt_num(x) for x in v["pv_fcf"]] + [""] * 5)
    g.append([""])
    g.append(["Sum of PV of Explicit FCFs", fmt_num(v["sum_pv_fcf"]), "", "", "", "", "", "", "", "", ""])
    g.append(["Terminal Value", fmt_num(v["terminal_value"]), "", "", "", "", "", "", "", "", ""])
    g.append(["PV of Terminal Value", fmt_num(v["pv_terminal"]), "", "", "", "", "", "", "", "", ""])
    g.append(["Enterprise Value", fmt_num(v["enterprise_value"]), "", "", "", "", "", "", "", "", ""])
    g.append(["(-) Net Debt", fmt_num(v["net_debt"]), "", "", "", "", "", "", "", "", ""])
    g.append(["Equity Value", fmt_num(v["equity_value"]), "", "", "", "", "", "", "", "", ""])
    g.append(["Diluted Shares (M)", fmt_num(v["shares"]), "", "", "", "", "", "", "", "", ""])
    g.append(["Implied Share Price", fmt_num(v["implied_price"], curr=True), "", "", "", "", "", "", "", "", ""])
    g.append([""])

    # ── sensitivity ──────────────────────────────────────────────────────────
    g.append(["SENSITIVITY: IMPLIED SHARE PRICE", "", "", "", "", "", "", "", "", "", ""])
    g.append(["WACC \\ Terminal Growth"] + s["growth_labels"] + [""] * 5)
    for i, wl in enumerate(s["wacc_labels"]):
        row = [wl] + [fmt_num(x, curr=True) for x in s["matrix"][i]] + [""] * 5
        g.append(row)

    return g


# ──────────────────────────────────────────────────────────────────────────────
# GOOGLE SHEETS UPLOAD
# ──────────────────────────────────────────────────────────────────────────────
def col_letter(idx):
    """1-based column index → letter (1→A, 27→AA)."""
    result = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        result = chr(65 + rem) + result
    return result


def upload_grid(spreadsheet_id, sheet_name, grid):
    """Write grid to Google Sheets via gog CLI in chunks."""
    if not grid:
        return

    # Ensure target sheet exists by writing a single cell first
    subprocess.run(
        ["gog", "sheets", "update", spreadsheet_id, f"{sheet_name}!A1", "", "--no-input"],
        capture_output=True,
    )

    chunk_rows = 40
    for start in range(0, len(grid), chunk_rows):
        chunk = grid[start : start + chunk_rows]
        s_row = start + 1
        e_row = start + len(chunk)
        max_cols = max(len(r) for r in chunk) if chunk else 1
        range_str = f"{sheet_name}!A{s_row}:{col_letter(max_cols)}{e_row}"
        payload = json.dumps(chunk)

        cmd = [
            "gog",
            "sheets",
            "update",
            spreadsheet_id,
            range_str,
            "--values-json",
            payload,
            "--input",
            "USER_ENTERED",
            "--no-input",
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode != 0:
            print(f"  ⚠️  rows {s_row}-{e_row}: {result.stderr.strip()}")
        else:
            print(f"  ✓  rows {s_row}-{e_row}")
        time.sleep(0.3)


# ──────────────────────────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Build an IB-quality DCF model")
    parser.add_argument("ticker", help="Stock ticker (e.g., AAPL)")
    parser.add_argument("--spreadsheet-id", "-s", required=True, help="Google Sheet ID")
    parser.add_argument("--sheet-name", default="DCF Model", help="Tab name")
    parser.add_argument("--rf", type=float, default=0.045, help="Risk-free rate")
    parser.add_argument("--beta", type=float, default=1.0, help="Beta")
    parser.add_argument("--erp", type=float, default=0.055, help="Equity risk premium")
    parser.add_argument("--terminal-growth", "-g", type=float, default=0.025, help="Terminal growth")
    parser.add_argument("--rev-growth", type=float, default=None, help="Override revenue growth")
    parser.add_argument("--ebitda-margin", type=float, default=None, help="Override EBITDA margin")
    parser.add_argument("--tax-rate", type=float, default=None, help="Override tax rate")
    args = parser.parse_args()
    if not EDGAR_CONTACT:
        sys.exit("Set SEC_EDGAR_CONTACT to your email address.")

    print(f"🔍  Fetching SEC EDGAR data for {args.ticker.upper()}...")
    cik = get_cik(args.ticker)
    print(f"   CIK: {cik}")
    facts = get_company_facts(cik)
    print("   ✓  Company facts loaded")

    assumptions = {
        "risk_free_rate": args.rf,
        "beta": args.beta,
        "erp": args.erp,
        "terminal_growth": args.terminal_growth,
        "rev_growth": args.rev_growth,
        "ebitda_margin": args.ebitda_margin,
        "tax_rate": args.tax_rate,
    }

    print("📊  Building DCF model...")
    model = DCFModel(args.ticker, facts, assumptions)
    print(f"   Historical years: {len(model.metrics.get('years', []))}")
    print(f"   WACC: {model.wacc['wacc']*100:.2f}%")
    print(f"   Implied Price: ${model.val['implied_price']:,.2f}")

    grid = build_grid(model)
    print(f"📤  Uploading to Google Sheets (tab: '{args.sheet_name}')...")
    upload_grid(args.spreadsheet_id, args.sheet_name, grid)

    print(f"\n✅  Done! View your model:")
    print(f"   https://docs.google.com/spreadsheets/d/{args.spreadsheet_id}/edit")


if __name__ == "__main__":
    main()
