"""
run_demo.py
===========
One-click demo of the Smart Business Automation Toolkit.

This script demonstrates:
  1. Fetching data from a live public API
  2. Cleaning and processing the data
  3. Generating a professional Excel report
  4. (Optional) Sending email notification

Run:
    python run_demo.py
"""

import sys
import os
import pandas as pd
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.api_connector import APIConnector
from modules.data_processor import DataProcessor
from modules.report_generator import ReportGenerator


def print_banner():
    print("\n" + "="*55)
    print("   Smart Business Automation Toolkit — DEMO")
    print("="*55 + "\n")


def print_step(n, total, msg):
    print(f"\n[{n}/{total}] {msg}...")


def run_demo():
    print_banner()
    total_steps = 4

    # ── Step 1: Fetch data ──────────────────────────────────────
    print_step(1, total_steps, "Fetching data from API")
    
    api = APIConnector(base_url="https://jsonplaceholder.typicode.com")
    
    posts_raw = api.get("/posts")
    users_raw = api.get("/users")
    
    posts_df = pd.json_normalize(posts_raw)
    users_df = pd.json_normalize(users_raw)[["id", "name", "email", "company.name"]]
    users_df.columns = ["userId", "author_name", "author_email", "company"]
    
    # Merge posts with user info
    df = posts_df.merge(users_df, on="userId", how="left")
    print(f"  ✓ Retrieved {len(df)} posts from {df['userId'].nunique()} users")

    # ── Step 2: Clean & process ─────────────────────────────────
    print_step(2, total_steps, "Cleaning & processing data")
    
    dp = DataProcessor(df)
    dp.clean()
    dp.add_column("title_length", lambda row: len(str(row.get("title", ""))))
    dp.add_column("body_word_count", lambda row: len(str(row.get("body", "")).split()))
    clean_df = dp.get()
    
    # Build summary metrics
    summary = dp.summarize()
    summary["Report Title"] = "Posts Analysis Report"
    summary["Data Source"] = "JSONPlaceholder API (demo)"
    summary["Top Author"] = clean_df.groupby("author_name").size().idxmax()
    summary["Most Prolific Company"] = clean_df.groupby("company").size().idxmax()

    # ── Step 3: Generate Excel report ──────────────────────────
    print_step(3, total_steps, "Generating Excel report")
    
    os.makedirs("outputs", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = f"outputs/demo_report_{timestamp}.xlsx"
    
    display_cols = ["id", "author_name", "company", "title", "title_length", "body_word_count"]
    display_df = clean_df[display_cols].rename(columns={
        "id": "Post ID",
        "author_name": "Author",
        "company": "Company",
        "title": "Title",
        "title_length": "Title Length",
        "body_word_count": "Word Count",
    })
    
    rg = ReportGenerator(title="Posts Analysis Report")
    rg.add_summary_sheet(summary, sheet_name="📊 Summary")
    rg.add_data_sheet(display_df, sheet_name="📋 All Posts")
    
    # Top authors sheet
    top_authors = (
        clean_df.groupby(["author_name", "company"])
        .agg(post_count=("id", "count"), avg_title_len=("title_length", "mean"))
        .reset_index()
        .sort_values("post_count", ascending=False)
        .rename(columns={"author_name": "Author", "company": "Company",
                          "post_count": "Posts Written", "avg_title_len": "Avg Title Length"})
    )
    top_authors["Avg Title Length"] = top_authors["Avg Title Length"].round(1)
    rg.add_data_sheet(top_authors, sheet_name="👥 Authors")
    
    rg.save(report_path)

    # ── Step 4: Done ────────────────────────────────────────────
    print_step(4, total_steps, "Wrapping up")
    print(f"  ✓ All done!")
    
    print("\n" + "="*55)
    print(f"  ✅  SUCCESS!")
    print(f"  📊  Report: {os.path.abspath(report_path)}")
    print(f"  📁  Check the 'outputs/' folder")
    print("="*55 + "\n")
    
    print("Report contains 3 sheets:")
    print("  📊 Summary   — key metrics at a glance")
    print("  📋 All Posts — full data with formatting")
    print("  👥 Authors   — breakdown by author & company")
    print()


if __name__ == "__main__":
    try:
        run_demo()
    except KeyboardInterrupt:
        print("\n\nCancelled by user.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure you have internet connection and dependencies installed.")
        print("Run: pip install -r requirements.txt")
