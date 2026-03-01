"""
data_processor.py
=================
Clean, transform, and summarize data from any source.

Usage:
    from modules.data_processor import DataProcessor

    dp = DataProcessor(df)
    dp.clean()
    dp.standardize_columns()
    summary = dp.summarize()
    clean_df = dp.get()
"""

import pandas as pd
import numpy as np
from datetime import datetime


class DataProcessor:
    def __init__(self, df):
        """
        Initialize with a DataFrame.
        
        Args:
            df (pd.DataFrame): Raw input data
        """
        self.df = df.copy()
        self._log = []

    def _note(self, msg):
        self._log.append(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")
        print(f"  {msg}")

    def clean(self):
        """Remove duplicates, strip whitespace, handle missing values."""
        before = len(self.df)
        
        # Remove duplicate rows
        self.df = self.df.drop_duplicates()
        dupes = before - len(self.df)
        
        # Strip whitespace from string columns
        for col in self.df.select_dtypes(include="object").columns:
            self.df[col] = self.df[col].str.strip()
        
        # Fill missing numeric values with 0
        num_cols = self.df.select_dtypes(include="number").columns
        self.df[num_cols] = self.df[num_cols].fillna(0)
        
        # Fill missing text values
        str_cols = self.df.select_dtypes(include="object").columns
        self.df[str_cols] = self.df[str_cols].fillna("N/A")
        
        self._note(f"Cleaned: {dupes} duplicates removed, {len(self.df)} rows kept")
        return self

    def standardize_columns(self):
        """Standardize column names: lowercase, underscores, no special chars."""
        self.df.columns = (
            self.df.columns
            .str.strip()
            .str.lower()
            .str.replace(r"[^a-z0-9_]", "_", regex=True)
            .str.replace(r"_+", "_", regex=True)
            .str.strip("_")
        )
        self._note("Column names standardized")
        return self

    def filter_rows(self, column, value=None, min_val=None, max_val=None, not_null=False):
        """
        Filter rows by column value or range.
        
        Args:
            column (str): Column to filter on
            value: Exact value to match
            min_val: Minimum value (inclusive)
            max_val: Maximum value (inclusive)
            not_null (bool): Keep only non-null rows
        """
        before = len(self.df)
        
        if not_null:
            self.df = self.df[self.df[column].notna()]
        if value is not None:
            self.df = self.df[self.df[column] == value]
        if min_val is not None:
            self.df = self.df[self.df[column] >= min_val]
        if max_val is not None:
            self.df = self.df[self.df[column] <= max_val]
        
        self._note(f"Filtered '{column}': {before - len(self.df)} rows removed, {len(self.df)} remain")
        return self

    def add_column(self, name, formula):
        """
        Add a computed column.
        
        Args:
            name (str): New column name
            formula (callable): Function applied to each row (lambda or function)
            
        Example:
            dp.add_column("full_name", lambda row: f"{row['first']} {row['last']}")
        """
        self.df[name] = self.df.apply(formula, axis=1)
        self._note(f"Added column: '{name}'")
        return self

    def summarize(self):
        """
        Generate summary statistics for the dataset.
        
        Returns:
            dict: Summary metrics
        """
        summary = {
            "Total Records": len(self.df),
            "Total Columns": len(self.df.columns),
            "Generated At": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        
        num_cols = self.df.select_dtypes(include="number").columns
        for col in num_cols:
            summary[f"{col} — Min"] = round(float(self.df[col].min()), 2)
            summary[f"{col} — Max"] = round(float(self.df[col].max()), 2)
            summary[f"{col} — Average"] = round(float(self.df[col].mean()), 2)
            summary[f"{col} — Total"] = round(float(self.df[col].sum()), 2)
        
        str_cols = self.df.select_dtypes(include="object").columns
        for col in str_cols:
            top_val = self.df[col].value_counts().idxmax() if len(self.df) > 0 else "N/A"
            summary[f"{col} — Most Common"] = str(top_val)
        
        self._note(f"Summary generated: {len(summary)} metrics")
        return summary

    def get(self):
        """Return the processed DataFrame."""
        return self.df

    def print_log(self):
        """Print all processing steps."""
        print("\n--- Processing Log ---")
        for line in self._log:
            print(line)


# ─── Quick demo ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import requests
    
    print("Demo: Processing API data...")
    data = requests.get("https://jsonplaceholder.typicode.com/posts").json()
    df = pd.json_normalize(data)
    
    dp = DataProcessor(df)
    dp.clean()
    dp.standardize_columns()
    dp.add_column("title_length", lambda row: len(str(row.get("title", ""))))
    dp.filter_rows("userid", min_val=1, max_val=5)
    
    summary = dp.summarize()
    print("\nSummary:")
    for k, v in list(summary.items())[:6]:
        print(f"  {k}: {v}")
    
    dp.print_log()
