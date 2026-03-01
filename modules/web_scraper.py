"""
web_scraper.py
==============
Scrape structured data from any website and export to CSV, Excel, or JSON.

Usage:
    from modules.web_scraper import WebScraper

    scraper = WebScraper(delay=1.5)
    data = scraper.scrape_table("https://example.com/data")
    scraper.export(data, "output.csv")
"""

import requests
import pandas as pd
from bs4 import BeautifulSoup
import time
import json
import os
from datetime import datetime


class WebScraper:
    def __init__(self, delay=1.0, timeout=15, max_retries=3):
        """
        Initialize the scraper.
        
        Args:
            delay (float): Seconds to wait between requests (be respectful!)
            timeout (int): Request timeout in seconds
            max_retries (int): Number of retry attempts on failure
        """
        self.delay = delay
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

    def _fetch(self, url):
        """Fetch a URL with retries and error handling."""
        for attempt in range(1, self.max_retries + 1):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                time.sleep(self.delay)
                return response
            except requests.exceptions.RequestException as e:
                print(f"  [Attempt {attempt}/{self.max_retries}] Error: {e}")
                if attempt < self.max_retries:
                    time.sleep(self.delay * 2)
        raise ConnectionError(f"Failed to fetch URL after {self.max_retries} attempts: {url}")

    def scrape_json_api(self, url, params=None):
        """
        Fetch data from a JSON API endpoint.
        
        Args:
            url (str): API endpoint URL
            params (dict): Optional query parameters
            
        Returns:
            pd.DataFrame: Normalized data as a DataFrame
        """
        print(f"  Fetching JSON from: {url}")
        response = self.session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()
        
        if isinstance(data, list):
            return pd.json_normalize(data)
        elif isinstance(data, dict):
            # Try to find the data array in common response structures
            for key in ["data", "results", "items", "records", "entries"]:
                if key in data and isinstance(data[key], list):
                    return pd.json_normalize(data[key])
            return pd.json_normalize([data])
        
        raise ValueError("Unexpected JSON structure. Expected list or dict.")

    def scrape_table(self, url, table_index=0):
        """
        Scrape an HTML table from a webpage.
        
        Args:
            url (str): Page URL
            table_index (int): Which table to scrape (0 = first)
            
        Returns:
            pd.DataFrame: Table data
        """
        print(f"  Scraping table from: {url}")
        response = self._fetch(url)
        soup = BeautifulSoup(response.text, "html.parser")
        tables = soup.find_all("table")
        
        if not tables:
            raise ValueError("No tables found on the page.")
        
        if table_index >= len(tables):
            raise ValueError(f"Table index {table_index} not found. Page has {len(tables)} table(s).")
        
        df = pd.read_html(str(tables[table_index]))[0]
        print(f"  ✓ Scraped {len(df)} rows from table")
        return df

    def scrape_list(self, url, item_selector, fields):
        """
        Scrape a list of items using CSS selectors.
        
        Args:
            url (str): Page URL
            item_selector (str): CSS selector for each item container
            fields (dict): {column_name: css_selector} mapping
            
        Returns:
            pd.DataFrame: Scraped items
            
        Example:
            fields = {
                "title": "h2.product-title",
                "price": "span.price",
                "rating": "div.rating"
            }
        """
        print(f"  Scraping items from: {url}")
        response = self._fetch(url)
        soup = BeautifulSoup(response.text, "html.parser")
        items = soup.select(item_selector)
        
        if not items:
            print(f"  ⚠ No items found with selector: {item_selector}")
            return pd.DataFrame()
        
        records = []
        for item in items:
            record = {}
            for col_name, selector in fields.items():
                element = item.select_one(selector)
                record[col_name] = element.get_text(strip=True) if element else None
            records.append(record)
        
        df = pd.DataFrame(records)
        print(f"  ✓ Scraped {len(df)} items")
        return df

    def export(self, df, filename, output_dir="outputs"):
        """
        Export DataFrame to file (auto-detects format from extension).
        
        Args:
            df (pd.DataFrame): Data to export
            filename (str): Output filename (.csv, .xlsx, or .json)
            output_dir (str): Output directory
            
        Returns:
            str: Full path to the saved file
        """
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
        ext = os.path.splitext(filename)[1].lower()
        
        if ext == ".csv":
            df.to_csv(filepath, index=False)
        elif ext == ".xlsx":
            df.to_excel(filepath, index=False)
        elif ext == ".json":
            df.to_json(filepath, orient="records", indent=2)
        else:
            raise ValueError(f"Unsupported format: {ext}. Use .csv, .xlsx, or .json")
        
        print(f"  ✓ Exported {len(df)} records to: {filepath}")
        return filepath


# ─── Quick demo ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    scraper = WebScraper(delay=1.0)
    
    print("Demo: Fetching public JSON API data...")
    df = scraper.scrape_json_api("https://jsonplaceholder.typicode.com/users")
    print(df[["id", "name", "email", "phone"]].head())
    
    scraper.export(df, "scraped_users.xlsx")
    print("\nDone! Check the outputs/ folder.")
