# HelloWork Job Scraper - Updated Structure

## ✅ Database Restructured

The database has been simplified to focus on data extraction only:

### JobOffer Model (Simplified)
- `id`: Primary key
- `filter_id`: Foreign key to SearchFilter
- `offer_id`: Unique HelloWork offer ID
- `title`: Job title
- `company`: Company name
- `location`: Job location
- `description`: Full job description
- `application_url`: URL to apply (direct or external)
- `discovered_at`: When the job was scraped

### Removed Fields
- ❌ `status` (pending, applied, external, failed)
- ❌ `contract_type`
- ❌ `salary`
- ❌ `applied_at`
- ❌ `external_apply_url`

## 🔄 Scraper Simplified

The scraper now only **extracts data** without attempting to apply:

1. Opens browser (visible mode with 500ms delays)
2. Navigates to HelloWork search results
3. For each job offer (max 10):
   - Clicks on the offer link
   - Extracts:
     - ✅ Title (using `[data-cy="jobTitle"]`)
     - ✅ Company (using `h1 a.tw-link-underline`)
     - ✅ Location (using first `li.tw-tag-secondary-s`)
     - ✅ Description (using `div[data-truncate-text-target="content"]`)
     - ✅ Application URL (from `[data-cy="applyButton"]` href or current URL)
   - Saves to database
   - Goes back to search results

## 🎯 How to Use

### 1. Start the Flask App
```bash
cd "/home/sellak/Desktop/Auto Alt"
source venv/bin/activate
python app.py
```
Access at: http://localhost:5000

### 2. Create a Filter
- Go to "Add New Filter"
- Enter keywords (e.g., "alternance informatique")
- Enter location (e.g., "Lyon")
- Set radius, contract type, time filter
- Save

### 3. Scrape Jobs
- Click "Scrape Jobs from HelloWork" on the dashboard
- Browser will open and scrape job data
- Jobs are saved to database with application URLs

### 4. Review & Apply
- Go to "Job Offers" page
- Browse extracted jobs with descriptions
- Click "Apply Now" to go to the application page
- Apply manually (the automation no longer auto-applies)

## 🧪 Test Scraper Standalone

```bash
cd "/home/sellak/Desktop/Auto Alt"
source venv/bin/activate
python test_scraper.py
```

This will:
- Create a test filter if none exists
- Ask for confirmation before scraping
- Run the scraper and show results

## 📁 Updated Files

### Modified:
- ✅ `app.py` - Simplified JobOffer model, removed status routes
- ✅ `scraper.py` - Completely rewritten for data extraction only
- ✅ `test_scraper.py` - Updated for new workflow
- ✅ `templates/index.html` - Removed status statistics
- ✅ `templates/jobs.html` - Simplified job list view

### Database:
- ✅ `instance/hellowork.db` - Reset with new schema

### Unchanged:
- `init_db.py` - Still works with new model
- `requirements.txt` - No changes needed
- `templates/filters.html` - Filter management unchanged
- `templates/new_filter.html` - Filter creation unchanged

## 🎬 Next Steps

1. Test the scraper with `python test_scraper.py`
2. Verify data extraction is working correctly
3. Check that application URLs are correct
4. Browse jobs in the web interface

## 🔧 Configuration

The scraper is set to:
- Process **10 jobs maximum** per run (configurable in scraper.py line 53)
- Wait **3 seconds** after clicking offers (configurable)
- Run with **visible browser** (`headless=False`)
- Use **500ms delays** between actions (`slow_mo=500`)

To process more jobs, edit `scraper.py` line 53:
```python
max_offers = 10  # Change this number
```
