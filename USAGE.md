# HelloWork Automation - Usage Guide

## 🎯 What it does

This application automatically scrapes job offers from HelloWork and can auto-apply to them:

- **Scrapes** job listings based on your filters (keywords, location, contract type, etc.)
- **Detects** application type:
  - ✅ **Direct applications**: Auto-applies by clicking "Postuler" twice
  - 🔗 **External applications**: Saves the URL for manual review
- **Stores** all job offers in a local SQLite database
- **Tracks** application status (pending, applied, external)

## 🚀 Getting Started

### 1. Start the Flask App

```bash
cd "/home/sellak/Desktop/Auto Alt"
source venv/bin/activate
python app.py
```

Then open your browser to: **http://localhost:5000**

### 2. Create a Search Filter

1. Click "New Filter" button
2. Fill in the form:
   - **Name**: Give your filter a name (e.g., "IT Alternance Lyon")
   - **Keywords**: Search terms (e.g., "alternance informatique")
   - **Location**: City or region (optional)
   - **Contract Type**: Choose from CDI, CDD, Alternance, etc.
   - **Radius**: Search radius in km
   - **Sort by**: Relevance or date
   - **Time filter**: Last 24h, 3 days, or week
   - **Active**: Check to enable this filter

3. Click "Create Filter"

### 3. Run the Scraper

**Option A: From Web Interface**
- Click the "Start Scraping" button on the homepage
- The browser will open automatically and process jobs

**Option B: From Command Line**
```bash
source venv/bin/activate
python test_scraper.py
```

### 4. View Results

- Go to the "Jobs" page to see all scraped offers
- Filter by status:
  - **Pending**: Not yet applied
  - **Applied**: Automatically applied
  - **External**: Requires manual application
  - **Failed**: Application failed

## ⚙️ How it Works

### Scraping Process

1. Opens Chrome browser (visible, not headless)
2. Navigates to HelloWork search results
3. For each job offer (limit: 10 per run):
   - Clicks on the offer to open details
   - Extracts: title, company, location
   - Checks application type:
     - If button says "Postuler sur le site du recruteur" → **External**
     - If button says just "Postuler" → **Direct application**
   - For direct applications:
     - Clicks first "Postuler" button
     - Waits for form to load (already auto-filled since you're logged in)
     - Clicks second "Postuler" to submit
   - Saves job to database
   - Goes back to search results
4. Browser closes automatically after 5 seconds

### Important Notes

 **You must be logged into HelloWork** in your Chrome browser before running the scraper!

- The scraper uses your existing browser session
- It expects the application form to be pre-filled
- Direct applications are submitted automatically

## 📊 Database

All data is stored in `hellowork.db` (SQLite):

### Tables

**SearchFilter**
- Filter configurations
- Enables/disables filters
- Tracks creation date

**JobOffer**  
- All scraped job offers
- Application status tracking
- URLs and metadata

### Checking the Database

```bash
source venv/bin/activate
python -c "
from app import app, db, JobOffer
with app.app_context():
    print(f'Total jobs: {JobOffer.query.count()}')
    print(f'Applied: {JobOffer.query.filter_by(status=\"applied\").count()}')
    print(f'External: {JobOffer.query.filter_by(status=\"external\").count()}')
"
```

## 🛠️ Configuration

### Scraper Settings (scraper.py)

- **max_jobs**: Currently set to 10 (line ~58)
- **slow_mo**: 500ms delay between actions (line ~37)
- **timeout**: 60 seconds for page loads (line ~42)

### To change limits:

Edit `scraper.py` line 58:
```python
max_jobs = min(10, len(job_links))  # Change 10 to your desired limit
```

## 🐛 Troubleshooting

### Browser doesn't open
- Make sure Playwright is installed: `playwright install chromium`
- Check virtual environment is activated

### "No active filters found"
- Create a filter and check the "Active" checkbox
- Or enable an existing filter from the Filters page

### Application not submitting
- Make sure you're logged into HelloWork
- Check that your profile is complete
- Some jobs require additional information

### Database errors
- Delete `hellowork.db` and run: `python init_db.py`

## 📁 Project Structure

```
Auto Alt/
 app.py                 # Flask application
 scraper.py            # Playwright scraper
 automation.py         # (Placeholder)
 init_db.py           # Database initialization
 test_scraper.py      # Standalone test script
 requirements.txt     # Python dependencies
 hellowork.db        # SQLite database
 templates/          # HTML templates
   ├── index.html
   ├── filters.html
   └── jobs.html
 static/            # CSS and assets
    └── css/style.css
```

## 🎯 Next Steps

- [ ] Add more sophisticated error handling
- [ ] Implement retry logic for failed applications
- [ ] Add email notifications
- [ ] Create a dashboard with statistics
- [ ] Add support for cover letters
- [ ] Implement rate limiting to avoid detection

## 📝 License

This is a personal automation tool. Use responsibly and in accordance with HelloWork's Terms of Service.
