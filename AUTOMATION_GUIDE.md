# HelloWork Job Automation - Complete System

## ✅ System Overview

This system automates job application on HelloWork with intelligent handling of direct and external applications:

- **Direct Applications (HelloWork)**: Automatically applied via automation
- **External Applications**: Listed for manual application with tracking

## 📊 Database Schema

### JobOffer Model
- `id`: Primary key
- `filter_id`: Foreign key to SearchFilter
- `offer_id`: Unique HelloWork offer ID
- `title`: Job title
- `company`: Company name
- `location`: Job location
- `description`: Full job description
- `application_url`: URL to apply
- `is_external`: Boolean (True = external recruiter site, False = direct HelloWork)
- `status`: Current status (see below)
- `applied_at`: Timestamp when applied
- `discovered_at`: When scraped

### Status Values
- `new`: Direct HelloWork application ready for automation
- `external`: External application requiring manual submission
- `applied`: Successfully applied (automated or manual)
- `waiting`: Application submitted but awaiting confirmation
- `failed`: Automation failed

## 🔄 Workflow

### 1. Scraping Phase
```bash
python app.py  # Start Flask server
# Visit http://localhost:5000
# Create filters → Click "Scrape Jobs"
```

The scraper:
- Opens browser (visible, 500ms delays)
- Navigates to HelloWork search results
- For each job offer (max 10):
  - Clicks offer link
  - Extracts: title, company, location, description
  - Detects application type:
    - Button text contains "site du recruteur" → External
    - Otherwise → Direct HelloWork
  - Saves to database with correct status
  - Goes back to results

### 2. Automation Phase (Direct Applications Only)
Click "Auto-Apply Direct Jobs" button

The automation:
- Opens browser (visible)
- For each job with `status='new'` and `is_external=False`:
  - Navigates to job page
  - Clicks first "Postuler" button
  - Waits for form (should be auto-filled)
  - Clicks second "Postuler" to submit
  - Checks for success message
  - Updates status:
    - Success message found → `applied`
    - No confirmation → `waiting`
    - Any error → `failed`

### 3. Manual Phase (External Applications)
For jobs with `status='external'`:
- Browse in "Job Offers" page
- Click "Apply External" → Opens recruiter's site
- Manually submit application
- Click "Mark Applied" → Updates status to `applied`

## 🎯 Key Features

### Intelligent Detection
- Detects external vs direct applications by:
  - Button text analysis ("site du recruteur")
  - URL structure (external domains)
  - Button href attribute

### Status Tracking
- Dashboard shows:
  - 🆕 New (direct apps ready)
  - ✅ Applied (completed)
  - ⏳ Waiting (pending confirmation)
  - 🔗 External (to do manually)

### Automation Safety
- Only processes direct HelloWork applications
- Visible browser for monitoring
- Slow delays (500ms) to appear human
- Error handling and rollback
- Status updates after each step

## 🚀 Quick Start

### 1. Installation
```bash
cd "/home/sellak/Desktop/Auto Alt"
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

### 2. Initialize Database
```bash
python init_db.py
```

### 3. Start Application
```bash
python app.py
# Visit http://localhost:5000
```

### 4. Usage Flow
1. **Create Filter**: Add search criteria (keywords, location, radius)
2. **Scrape Jobs**: Click button to extract offers
3. **Review Results**: Check dashboard statistics
4. **Auto-Apply**: Click button to process direct applications
5. **Manual External**: Apply to external jobs and mark complete

## 🧪 Testing

### Test Scraper Only
```bash
python test_scraper.py
```
This runs scraper without starting Flask server.

### Test Automation
```bash
# First scrape some jobs
python test_scraper.py

# Then run automation manually
python -c "
from app import app, db, JobOffer
from automation import auto_apply_direct_jobs

with app.app_context():
    jobs = JobOffer.query.filter_by(status='new', is_external=False).all()
    print(f'Found {len(jobs)} direct jobs')
    if jobs:
        result = auto_apply_direct_jobs(jobs)
        print(result)
"
```

## 📁 File Structure

```
Auto Alt/
├── app.py                  # Flask application & routes
├── scraper.py              # Job scraping with Playwright
├── automation.py           # Auto-apply for direct jobs
├── init_db.py              # Database initialization
├── test_scraper.py         # Standalone scraper test
├── requirements.txt        # Python dependencies
├── instance/
│   └── hellowork.db       # SQLite database
├── templates/
│   ├── index.html         # Dashboard
│   ├── jobs.html          # Job list with actions
│   ├── filters.html       # Filter management
│   └── ...
└── static/
    └── css/
        └── style.css      # Styling
```

## ⚙️ Configuration

### Scraper Settings (scraper.py)
```python
max_offers = 10              # Line 53: Jobs per run
slow_mo=500                  # Line 32: Delay between actions (ms)
headless=False               # Line 31: Visible browser
time.sleep(3)                # Lines 51, 108: Page load wait (seconds)
```

### Automation Settings (automation.py)
```python
slow_mo=500                  # Line 29: Delay between actions
page.set_default_timeout(60000)  # Line 39: 60 second timeout
```

## 🔧 Troubleshooting

### "Apply button not found"
- Button selector may have changed
- Update selector in `automation.py` line 54: `[data-cy="applyButton"]`

### "Second apply button not found"
- Form may use different button
- Add selector to list in `automation.py` lines 81-85

### Jobs marked as "waiting" instead of "applied"
- Success message selector needs update
- Add patterns to `automation.py` lines 103-108

### All jobs showing as external
- Detection logic may need adjustment
- Check button text patterns in `scraper.py` lines 164-169

## 📊 Status Dashboard

Visit `/jobs` to see all offers with:
- Type (Direct/External)
- Status (New/Applied/Waiting/External/Failed)
- Actions (View/Apply External/Mark Applied)

## 🔒 Important Notes

1. **Login Required**: Must be logged into HelloWork before running automation
2. **Rate Limiting**: Process 10 jobs at a time to avoid detection
3. **Visible Browser**: Helps monitoring and appears more human
4. **Status Updates**: Check status after automation to verify success
5. **External Jobs**: Must be applied manually on recruiter sites

## 📈 Next Steps

After basic setup:
1. Test with small batch (10 jobs)
2. Verify automation success rate
3. Adjust selectors if needed
4. Increase batch size if stable
5. Set up regular scraping schedule

## 💡 Tips

- **Best Times**: Scrape during business hours for fresh listings
- **Check Filters**: Use specific keywords to reduce external jobs
- **Monitor First Run**: Watch browser during first automation
- **Update Selectors**: HelloWork may change HTML structure
- **Backup Database**: Copy `instance/hellowork.db` before major changes

## 🆘 Support

Check logs in terminal for:
- Scraper output (extraction details)
- Automation progress (click confirmations)
- Error messages (with stack traces)

Database queries:
```bash
# Check job counts by status
python -c "
from app import app, db, JobOffer
with app.app_context():
    from sqlalchemy import func
    results = db.session.query(JobOffer.status, func.count(JobOffer.id)).group_by(JobOffer.status).all()
    for status, count in results:
        print(f'{status}: {count}')
"
```
