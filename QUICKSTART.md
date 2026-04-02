# 🚀 Quick Start Guide - HelloWork Auto Apply

## ✅ Database Ready

The database has been initialized with:
- SearchFilter (with time_filter: h/d/w)
- JobOffer (with application_status tracking)

## Start the App

```bash
./run.sh
```

Open: **http://localhost:5000**

## Workflow

### 1. Create Filter
- Keywords: `alternance informatique`
- Location: `Paris`
- Time: Last 24 hours
- Active: ✓

### 2. Scrape Jobs
Click **"Scrape New Jobs"** → Jobs saved with status "new"

### 3. Process Applications
Click **"Process Applications"** → Watch browser automate:
- **Direct apply** → ✅ Applied
- **External** → 🔗 URL saved

### 4. Review
Check **Jobs** page → External tab for manual applications

## Enable Real Submissions

Edit `automation.py` line ~123:
Uncomment: `submit_button.click()`

## Troubleshooting

**Database reset:**
```bash
source venv/bin/activate
python init_db.py
```

**Check running processes:**
```bash
ps aux | grep "python app.py"
```

Happy job hunting! 🎉
