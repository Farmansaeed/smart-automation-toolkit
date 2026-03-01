# 🤖 Smart Business Automation Toolkit

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge)

A professional Python toolkit for automating repetitive business tasks — built for real-world use.  
Covers **web scraping**, **API integration**, **data processing**, **Excel reporting**, and **email automation**.

---

## 📦 What's Inside

| Module | Description |
|--------|-------------|
| `web_scraper.py` | Scrape any website and export clean data to CSV/Excel |
| `api_connector.py` | Connect to any REST API with auth, retries, and error handling |
| `data_processor.py` | Clean, transform, and summarize data from any source |
| `report_generator.py` | Generate formatted Excel reports with charts and summary stats |
| `email_notifier.py` | Send automated email reports when tasks complete |
| `scheduler.py` | Run any script automatically on a schedule |

---

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/smart-automation-toolkit.git
cd smart-automation-toolkit
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run a demo
```bash
# Scrape data and generate an Excel report in one command
python run_demo.py
```

---

## 📸 Sample Output

```
==================================================
  Smart Business Automation Toolkit
==================================================

[1/5] Fetching data from source...     ✓  42 records retrieved
[2/5] Cleaning & validating data...    ✓  3 duplicates removed
[3/5] Processing & summarizing...      ✓  8 metrics calculated
[4/5] Generating Excel report...       ✓  Report saved: output_report.xlsx
[5/5] Sending email notification...    ✓  Email sent to: client@example.com

==================================================
  ✅  ALL DONE! Report ready in /outputs folder
==================================================
```

---

## 🛠 Module Details

### 🔍 Web Scraper
- Scrapes structured data from any public URL
- Handles pagination automatically
- Exports to CSV, Excel, or JSON
- Respects rate limits (no bans)

### 🔌 API Connector
- Works with any REST API (GET, POST, PUT, DELETE)
- Supports API Key, Bearer Token, and Basic Auth
- Auto-retry on failure with exponential backoff
- Full response logging

### 📊 Data Processor
- Removes duplicates and empty rows
- Standardizes column formats
- Calculates summary statistics
- Filters and sorts by any column

### 📈 Report Generator
- Professional Excel output with color-coded headers
- Summary sheet with key metrics
- Auto-adjusted column widths
- Ready to send directly to clients

### 📧 Email Notifier
- Sends automated emails with attachments
- Works with Gmail, Outlook, or any SMTP server
- HTML email templates included

### ⏰ Scheduler
- Run any script daily, weekly, or on custom schedule
- Logs all runs with timestamps
- Sends alert if a job fails

---

## 💼 Real Use Cases

- ✅ Scrape competitor pricing daily → get Excel report every morning
- ✅ Pull sales data from API → auto-generate weekly summary email
- ✅ Monitor a website for changes → get notified instantly
- ✅ Clean and merge messy CSV files → deliver formatted report
- ✅ Automate invoice data extraction → save hours per week

---

## 📋 Requirements

```
requests>=2.28.0
pandas>=1.5.0
openpyxl>=3.0.10
beautifulsoup4>=4.11.0
schedule>=1.1.0
python-dotenv>=0.21.0
```

---

## 📁 Project Structure

```
smart_automation_toolkit/
├── modules/
│   ├── web_scraper.py        # Web scraping engine
│   ├── api_connector.py      # REST API integration
│   ├── data_processor.py     # Data cleaning & transformation
│   ├── report_generator.py   # Excel report builder
│   ├── email_notifier.py     # Email automation
│   └── scheduler.py          # Task scheduling
├── examples/
│   ├── example_scrape.py     # Example: scrape & export data
│   ├── example_api.py        # Example: fetch API & report
│   └── example_full.py       # Example: full end-to-end pipeline
├── outputs/                  # Generated reports go here
├── run_demo.py               # One-click demo
├── requirements.txt          # Dependencies
├── config.env.example        # Config template
└── README.md
```

---

## ⚙️ Configuration

Copy the example config and fill in your details:

```bash
cp config.env.example config.env
```

```env
# config.env
EMAIL_SENDER=your@gmail.com
EMAIL_PASSWORD=your_app_password
EMAIL_RECIPIENT=client@example.com
API_KEY=your_api_key_here
```

---

## 🤝 Hire Me

This toolkit is a sample of my work. I build custom Python automation solutions for businesses.

📬 **Available for freelance projects on Upwork**  
🔧 **Specialties:** Python · REST APIs · Web Scraping · Automation · AI Integration  
⚡ **Typical delivery:** 24–48 hours

---

## 📄 License

MIT License — free to use and modify.
