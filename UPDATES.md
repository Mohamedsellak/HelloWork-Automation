# HelloWork Auto Apply - Updated Architecture

## ✅ What Was Changed

### 1. **Simplified Architecture - No Profile Needed**
   - Removed UserProfile model and profile page
   - Removed Application tracking table
   - All application data is now stored directly in JobOffer model
   - You're already logged into HelloWork, so no need for profile information

### 2. **Smart Application Detection**
   - **Direct Apply**: Detects "Postuler" button → applies automatically (2 clicks)
   - **External Apply**: Detects "Postuler sur le site du recruteur" → saves external URL for manual processing

### 3. **Enhanced Job Status Tracking**
   Application statuses in JobOffer model:
   - `new` - Just discovered, not yet processed
   - `applied` - Successfully applied via automation
   - `external` - Requires external application (URL saved)
   - `failed` - Automation encountered an error

### 4. **Time Filter Support**
   Added time filter parameter to search filters:
   - `h` = Last 24 hours
   - `d` = Last 3 days  
   - `w` = Last week (default)

### 5. **Improved Dashboard**
   - 6 statistics cards showing:
     * Total jobs found
     * Applied directly count
     * External applications count
     * New (unprocessed) jobs
     * Failed attempts
     * Active filters
   - Filter status tabs on jobs page
   - Visual browser automation (non-headless mode)

### 6. **Playwright Integration**
   - Replaced Selenium with Playwright
   - Visible browser mode to watch the process
   - Slower execution with `slow_mo=500` for visibility
   - Better error handling and detection

## 🎯 How It Works Now

### Step 1: Create Search Filters
Go to **Filters** → **New Filter** and configure:
- Keywords (e.g., "alternance informatique")
- Location (e.g., "Paris")
- Contract type (Alternance, CDI, CDD, Stage, Travail_temp)
- Time filter (24h, 3 days, week)
- Search radius
- Sort by (relevance or date)

### Step 2: Scrape Jobs
Click **"Scrape New Jobs"** on dashboard:
- Fetches job offers from HelloWork based on active filters
- Parses job details (title, company, location, URL)
- Stores in database with status = 'new'
- Avoids duplicates using external_id

### Step 3: Process Applications
Click **"Process Applications"** on dashboard:
- Opens visible Chromium browser
- For each new job:
  1. Navigates to job URL
  2. Detects button type:
     - **"Postuler"** → Clicks twice (open form + submit)
     - **"Postuler sur le site du recruteur"** → Saves external URL
  3. Updates job status accordingly
- Shows real-time progress in terminal
- Keeps browser open 10 seconds for review

### Step 4: Review Results
Go to **Jobs** page:
- Filter by status (All, New, Applied, External, Failed)
- View external application links
- Check notes for any errors
- Manual handle external applications

## 📊 Statistics Dashboard

The dashboard shows:
- **Total Jobs Found**: All jobs in database
- **Applied Directly**: Successfully auto-applied
- **External Applications**: Require manual application on recruiter's site
- **New (Not Processed)**: Awaiting automation
- **Failed**: Errors during processing
- **Active Filters**: Number of enabled search filters

## 🔧 Technical Details

### Database Schema

**JobOffer**:
- `external_id` (unique) - Prevents duplicates
- `title`, `company`, `location`, `contract_type`, `salary`
- `url` - Link to job offer on HelloWork
- `application_status` - new/applied/external/failed
- `external_apply_url` - For external applications
- `applied_at` - Timestamp when applied
- `notes` - Error messages or additional info

**SearchFilter**:
- `name`, `keywords`, `location`
- `contract_type` - CDI/CDD/Alternance/Stage/Travail_temp
- `time_filter` - h/d/w (24h/3days/week)
- `radius` - Search radius in km
- `sort_by` - relevance/date
- `is_active` - Enable/disable filter

### URL Parameters

HelloWork search URL format:
```
https://www.hellowork.com/fr-fr/emploi/recherche.html?
  k=alternance+informatique      # Keywords
  l=Paris                         # Location
  c=Alternance                    # Contract type
  d=w                            # Time filter (h/d/w)
  st=relevance                   # Sort by
  msa=0                          # Radius
```

## ⚠️ Important Notes

1. **Browser Login**: Make sure you're logged into HelloWork in your default Chrome profile
2. **Safety Mode**: By default, the submit button click is commented out in `automation.py`
3. **Uncomment to Apply**: Remove comment from line ~123 in automation.py:
   ```python
   # submit_button.click()  # UNCOMMENT THIS LINE
   ```
4. **CSS Selectors**: May need updates if HelloWork changes their HTML structure
5. **Rate Limiting**: Automation includes 3-second delays between jobs

## 🚀 Quick Start

```bash
# Start the application
./run.sh

# Or manually:
source venv/bin/activate
python app.py

# Open browser
http://localhost:5000
```

## 📝 Next Steps

1. Create your first search filter
2. Test scraping with "Scrape New Jobs"
3. Review the discovered jobs
4. Uncomment submit line in automation.py when ready
5. Run "Process Applications" and watch the automation

---

**Technology Stack**:
- Flask (Web framework)
- SQLAlchemy (Database ORM)
- Playwright (Browser automation)
- BeautifulSoup4 (HTML parsing)
- SQLite (Local database)
