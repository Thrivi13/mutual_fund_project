"""
DAY 1 — Tasks 6 & 7: Fund Master Exploration + AMFI Code Validation
Explores the fund master dataset and validates scheme codes against NAV history.

Run: python notebooks/03_fund_master_explore.py
Prerequisite: Run 01_data_ingestion.py and 02_fetch_nav.py first.
"""

import pandas as pd
import os

RAW_DIR = "data/raw"
REPORTS_DIR = "reports"

# ── Adjust these filenames to match your actual dataset names ─────────────────
FUND_MASTER_FILE = "01_fund_master.csv"       
NAV_HISTORY_FILE = "02_nav_history.csv"       


# ── Load datasets ─────────────────────────────────────────────────────────────
def load_dataset(filename: str) -> pd.DataFrame | None:
    path = os.path.join(RAW_DIR, filename)
    if not os.path.exists(path):
        print(f"  [WARN] File not found: {path}")
        return None
    df = pd.read_csv(path, low_memory=False)
    print(f"  Loaded '{filename}': {df.shape[0]:,} rows × {df.shape[1]} cols")
    return df


# ── Task 6: Fund master exploration ──────────────────────────────────────────
def explore_fund_master(df: pd.DataFrame):
    print(f"\n{'='*60}")
    print("  TASK 6 — Fund Master Exploration")
    print(f"{'='*60}")

    # Detect column names flexibly (handles varied naming conventions)
    cols = {c.lower().strip(): c for c in df.columns}

    def col(key):
        """Return actual column name matching a keyword, or None."""
        matches = [c for k, c in cols.items() if key in k]
        return matches[0] if matches else None

    fund_house_col = col("fund_house") or col("amc") or col("house")
    category_col = col("category")
    sub_cat_col = col("sub_cat") or col("sub-cat") or col("subcategory")
    risk_col = col("risk")
    code_col = col("scheme_code") or col("amfi") or col("code")

    def print_uniques(label, column):
        if column and column in df.columns:
            vals = df[column].dropna().unique()
            print(f"\n  {label} ({len(vals)} unique):")
            for v in sorted(vals):
                count = (df[column] == v).sum()
                print(f"    • {v:<45} ({count:,} schemes)")
        else:
            print(f"\n  ⚠  Could not find column for: {label}")

    print_uniques("Fund Houses", fund_house_col)
    print_uniques("Categories", category_col)
    print_uniques("Sub-Categories", sub_cat_col)
    print_uniques("Risk Grades", risk_col)

    # AMFI Scheme Code structure analysis
    if code_col:
        codes = df[code_col].dropna().astype(str)
        print(f"\n  AMFI Scheme Code Structure:")
        print(f"    Total codes      : {len(codes):,}")
        print(f"    Unique codes     : {codes.nunique():,}")
        print(f"    Code lengths     : {codes.str.len().value_counts().to_dict()}")
        print(f"    Sample codes     : {codes.head(5).tolist()}")
        print(f"\n  Note: AMFI codes are numeric identifiers (typically 6 digits)")
        print(f"  assigned sequentially by AMFI to each scheme/plan/option.")

    return code_col


# ── Task 7: AMFI Code Validation ─────────────────────────────────────────────
def validate_amfi_codes(fund_master: pd.DataFrame, nav_history: pd.DataFrame,
                        master_code_col: str):
    print(f"\n{'='*60}")
    print("  TASK 7 — AMFI Code Validation")
    print(f"{'='*60}")

    # Find code column in nav_history
    nav_cols = {c.lower().strip(): c for c in nav_history.columns}
    nav_code_col = next(
        (c for k, c in nav_cols.items() if "code" in k or "amfi" in k), None
    )

    if not nav_code_col:
        print("  [ERROR] Could not find scheme code column in nav_history.")
        return

    master_codes = set(fund_master[master_code_col].dropna().astype(str))
    nav_codes = set(nav_history[nav_code_col].dropna().astype(str))

    in_both = master_codes & nav_codes
    master_only = master_codes - nav_codes   # in fund_master but missing from nav
    nav_only = nav_codes - master_codes       # in nav but missing from fund_master

    print(f"\n  Codes in fund_master           : {len(master_codes):,}")
    print(f"  Codes in nav_history           : {len(nav_codes):,}")
    print(f"  ✓ Matched (in both)            : {len(in_both):,}")
    print(f"  ⚠  In master but NOT in nav    : {len(master_only):,}")
    print(f"  ⚠  In nav but NOT in master    : {len(nav_only):,}")

    match_pct = len(in_both) / len(master_codes) * 100 if master_codes else 0
    print(f"\n  Match rate: {match_pct:.1f}%")

    # Write data quality summary
    os.makedirs(REPORTS_DIR, exist_ok=True)
    report_path = os.path.join(REPORTS_DIR, "day1_data_quality_summary.txt")

    with open(report_path, "w",encoding="utf-8") as f:
        f.write("DAY 1 — DATA QUALITY SUMMARY\n")
        f.write("="*60 + "\n\n")
        f.write(f"fund_master codes  : {len(master_codes):,}\n")
        f.write(f"nav_history codes  : {len(nav_codes):,}\n")
        f.write(f"Matched codes      : {len(in_both):,} ({match_pct:.1f}%)\n")
        f.write(f"Missing from nav   : {len(master_only):,}\n")
        f.write(f"Extra in nav       : {len(nav_only):,}\n\n")

        if master_only:
            f.write("CODES IN FUND_MASTER BUT MISSING FROM NAV_HISTORY:\n")
            for c in sorted(master_only)[:50]:
                f.write(f"  {c}\n")
            if len(master_only) > 50:
                f.write(f"  ... and {len(master_only)-50} more\n")
            f.write("\n")

        if nav_only:
            f.write("CODES IN NAV_HISTORY BUT MISSING FROM FUND_MASTER:\n")
            for c in sorted(nav_only)[:50]:
                f.write(f"  {c}\n")
            if len(nav_only) > 50:
                f.write(f"  ... and {len(nav_only)-50} more\n")

        f.write("\n" + "="*60 + "\n")
        f.write("CONCLUSION:\n")
        if match_pct == 100:
            f.write("  ✓ All fund_master codes present in nav_history. Data is consistent.\n")
        elif match_pct >= 90:
            f.write(f"  ⚠  {100-match_pct:.1f}% of codes missing from nav_history.\n")
            f.write("  Possible reasons: newly listed schemes, discontinued funds,\n")
            f.write("  or data pipeline gaps. Flag for investigation.\n")
        else:
            f.write(f"  ✗ Significant mismatch ({100-match_pct:.1f}% codes missing).\n")
            f.write("  Data quality issue — review source files before analysis.\n")

    print(f"\n  ✓ Data quality report saved: {report_path}")
    return report_path


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print(f"\n{'#'*60}")
    print(f"  Fund Master Exploration + Code Validation")
    print(f"{'#'*60}")

    fund_master = load_dataset(FUND_MASTER_FILE)
    nav_history = load_dataset(NAV_HISTORY_FILE)

    if fund_master is None:
        print(f"\n[ACTION REQUIRED] Place your fund master CSV in data/raw/")
        print(f"  Expected filename: {FUND_MASTER_FILE}")
        print(f"  Or update FUND_MASTER_FILE variable in this script.")
        return

    master_code_col = explore_fund_master(fund_master)

    if nav_history is not None and master_code_col:
        validate_amfi_codes(fund_master, nav_history, master_code_col)
    else:
        print(f"\n[INFO] Skipping code validation — nav_history not loaded.")
        print(f"  Place nav_history CSV in data/raw/ and re-run.")


if __name__ == "__main__":
    main()
