# HelloWork Automation

A Flask web application to automate job applications for alternance (apprenticeship) offers on HelloWork.

## Features

- 🔍 **Search Filters**: Create and manage multiple search filters with custom keywords and locations
- 🤖 **Web Scraping**: Automatically scrape job offers from HelloWork based on your filters
- 📊 **Job Tracking**: Track discovered jobs and their application status
- ✉️ **Auto-Apply**: Automatically apply to jobs (requires Selenium setup)
- 📈 **Dashboard**: View statistics and recent activities
- 💾 **SQLite Database**: Local storage for all your data

## Installation

1. **Clone or navigate to the project directory**:
```bash
cd "/home/sellak/Desktop/Auto Alt"
```

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Install ChromeDriver for Selenium** (for auto-apply feature):
```bash
# On Ubuntu/Debian
sudo apt-get install chromium-chromedriver

# Or download from: https://chromedriver.chromium.org/
```

## Usage

1. **Start the Flask application**:
```bash
python app.py
```

2. **Open your browser** and navigate to:
```
http://localhost:5000
```

3. **Setup your profile**:
   - Go to "Profile" menu
   - Fill in your details (name, email, phone)
   - Add a cover letter template

4. **Create search filters**:
   - Go to "Filters" menu
   - Click "New Filter"
   - Configure your search criteria:
     - Keywords (e.g., "alternance informatique")
     - Location (e.g., "Paris")
     - Contract type
     - Search radius

5. **Scrape jobs**:
   - From the Dashboard, click "Scrape Jobs"
   - The system will fetch jobs matching your active filters

6. **Auto-apply** (experimental):
   - Review the jobs in the "Jobs" menu
   - Click "Auto Apply" on the Dashboard
   - The system will attempt to apply to new jobs

## Project Structure

```
Auto Alt/
├── app.py                  # Main Flask application
├── scraper.py             # Web scraping logic
├── automation.py          # Auto-apply automation
├── requirements.txt       # Python dependencies
├── hellowork.db          # SQLite database (created on first run)
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── filters.html
│   ├── filter_form.html
│   ├── jobs.html
│   ├── applications.html
│   └── profile.html
└── static/
    └── css/
        └── style.css     # Styling

```

## Database Schema

### SearchFilter
- Filter configurations for job searches
- Fields: name, keywords, location, contract_type, radius, sort_by, is_active

### JobOffer
- Discovered job offers
- Fields: title, company, location, contract_type, description, url, posted_date

### Application
- Application tracking
- Fields: job_offer_id, status (pending/applied/failed), applied_at, notes

### UserProfile
- Your profile information
- Fields: full_name, email, phone, cv_path, cover_letter_template

## Important Notes

⚠️ **Educational Purpose**: This tool is for educational purposes only. Always:
- Respect website terms of service
- Review job offers before applying
- Use rate limiting to avoid overwhelming the server
- Be aware that web scraping may violate terms of service

⚠️ **Web Scraping Disclaimer**: 
- The scraper uses placeholder CSS selectors
- You need to inspect HelloWork's actual HTML structure and update selectors in `scraper.py`
- Websites change their structure frequently - maintenance required

⚠️ **Auto-Apply Caution**:
- The auto-apply feature is experimental
- Test thoroughly before using on real applications
- Currently configured to NOT actually submit (uncomment in automation.py)
- Some sites use CAPTCHA or anti-bot measures

## Customization

### Update CSS Selectors

Edit `scraper.py` to match HelloWork's actual HTML structure:

```python
# Example - update these selectors based on actual page
job_cards = soup.find_all('article', class_='actual-job-card-class')
title = card.find('h2', class_='actual-title-class')
```

### Modify Auto-Apply Logic

Edit `automation.py` to customize the application process:

```python
# Update form field selectors
name_field = driver.find_element(By.CSS_SELECTOR, "actual-name-input-selector")
```

## Troubleshooting

**Database not created**:
- Ensure you have write permissions in the directory
- Check that SQLAlchemy is installed correctly

**Scraping returns no jobs**:
- Inspect the HelloWork page and update CSS selectors in `scraper.py`
- Check your internet connection
- Verify the search URL is correct

**Auto-apply not working**:
- Ensure ChromeDriver is installed and in PATH
- Check Selenium version compatibility
- Inspect the actual application form structure on HelloWork

## License

This project is for educational purposes. Use responsibly and in accordance with applicable laws and website terms of service.

## Contributing

Feel free to improve the scraper selectors, add features, or fix bugs!
# HelloWork-Automation
