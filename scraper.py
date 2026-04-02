"""
HelloWork Job Scraper - Professional Implementation
Uses JSON-LD structured data from HelloWork pages for reliable data extraction.

HTML Structure (verified via curl analysis):
- Search results: Job IDs in window.dataLayer.idOffre (comma-separated)
- Job detail: <script type="application/ld+json"> with JobPosting schema
  - title, url, directApply, hiringOrganization.name, jobLocation.address
- Apply button: a[data-cy="applyButton"]
  - Direct: "Postuler"
  - External: "Postuler sur le site du recruteur"
"""

from playwright.sync_api import sync_playwright
from app import app, db, JobOffer
import time
import re
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def extract_job_ids_from_datalayer(page) -> list:
    """Extract job IDs from window.dataLayer on search results page."""
    try:
        result = page.evaluate('''() => {
            if (window.dataLayer) {
                for (let item of window.dataLayer) {
                    if (item.idOffre) {
                        return item.idOffre;
                    }
                }
            }
            return null;
        }''')
        
        if result:
            job_ids = [jid.strip() for jid in result.split(',') if jid.strip()]
            logger.info(f"Extracted {len(job_ids)} job IDs from dataLayer")
            return job_ids
    except Exception as e:
        logger.error(f"Failed to extract from dataLayer: {e}")
    
    return []


def extract_job_ids_from_links(page) -> list:
    """Fallback: Extract job IDs from href links on the page."""
    job_ids = []
    try:
        links = page.query_selector_all('a[href*="/fr-fr/emplois/"]')
        for link in links:
            href = link.get_attribute('href')
            if href:
                match = re.search(r'/emplois/(\d+)\.html', href)
                if match:
                    job_id = match.group(1)
                    if job_id not in job_ids:
                        job_ids.append(job_id)
        logger.info(f"Extracted {len(job_ids)} job IDs from links")
    except Exception as e:
        logger.error(f"Failed to extract from links: {e}")
    
    return job_ids


def parse_json_ld_job_posting(page) -> dict | None:
    """
    Parse JSON-LD JobPosting schema from the page.
    
    Expected structure:
    {
        "@type": "JobPosting",
        "title": "Job Title",
        "url": "https://www.hellowork.com/fr-fr/emplois/12345.html",
        "directApply": true|false,
        "hiringOrganization": { "name": "Company" },
        "jobLocation": { "address": { "addressLocality": "City", "postalCode": "00000" } },
        "description": "HTML description"
    }
    """
    try:
        json_ld_scripts = page.query_selector_all('script[type="application/ld+json"]')
        
        for script in json_ld_scripts:
            content = script.text_content()
            if content and 'JobPosting' in content:
                try:
                    data = json.loads(content)
                    if data.get('@type') == 'JobPosting':
                        return data
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        logger.error(f"Failed to parse JSON-LD: {e}")
    
    return None


def extract_job_data(job_posting: dict, job_id: str) -> dict:
    """Extract and normalize job data from JSON-LD JobPosting."""
    
    # Title
    title = job_posting.get('title', '').strip()
    
    # Company name
    company = ''
    hiring_org = job_posting.get('hiringOrganization', {})
    if isinstance(hiring_org, dict):
        company = hiring_org.get('name', '').strip()
    
    # Location (City - PostalCode)
    location = ''
    job_location = job_posting.get('jobLocation', {})
    if isinstance(job_location, dict):
        address = job_location.get('address', {})
        if isinstance(address, dict):
            city = address.get('addressLocality', '').strip()
            postal = address.get('postalCode', '').strip()
            if city and postal:
                location = f"{city} - {postal}"
            elif city:
                location = city
    
    # Description - clean HTML tags
    description_raw = job_posting.get('description', '')
    description = re.sub(r'<[^>]+>', ' ', description_raw)
    description = re.sub(r'\s+', ' ', description).strip()
    description = description[:5000]  # Limit length
    
    # URL from JSON-LD (reliable)
    url = job_posting.get('url', f"https://www.hellowork.com/fr-fr/emplois/{job_id}.html")
    
    # Direct apply flag
    direct_apply = job_posting.get('directApply', False)
    
    return {
        'title': title,
        'company': company,
        'location': location,
        'description': description,
        'url': url,
        'direct_apply': direct_apply
    }


def get_total_results_count(page) -> int:
    """Extract total results count from dataLayer."""
    try:
        result = page.evaluate('''() => {
            if (window.dataLayer) {
                for (let item of window.dataLayer) {
                    if (item["Compteur-Offre"]) {
                        return parseInt(item["Compteur-Offre"]);
                    }
                }
            }
            return 0;
        }''')
        return result or 0
    except Exception as e:
        logger.error(f"Failed to get total count: {e}")
        return 0


def scrape_hellowork(search_filter, max_jobs_per_page=30):
    """
    Scrape HelloWork job offers based on the search filter with DYNAMIC pagination.
    Automatically detects total pages and scrapes all of them.
    
    Pagination structure (verified via curl):
    - 30 jobs per page
    - URL parameter: &p=<page_number> (1-indexed)
    - Total count in dataLayer["Compteur-Offre"]
    - Total pages = ceil(total_count / 30)
    
    Args:
        search_filter: SearchFilter object with search parameters
        max_jobs_per_page: Max jobs to process per page (default: 30)
    
    Returns: Number of new jobs saved
    """
    
    # Store filter data before browser operations
    filter_id = search_filter.id
    keywords = search_filter.keywords
    location_filter = search_filter.location or ''
    sort_by = search_filter.sort_by
    contract_type = search_filter.contract_type
    radius = search_filter.radius
    time_filter = search_filter.time_filter
    
    # Build base search URL with proper encoding
    from urllib.parse import urlencode
    base_url = "https://www.hellowork.com/fr-fr/emploi/recherche.html"
    params = {
        'k': keywords,
        'l': location_filter,
        'st': sort_by,
        'c': contract_type,
        'cod': 'all',
        'msa': str(radius),
        'd': time_filter
    }
    base_search_url = f"{base_url}?{urlencode(params)}"
    
    logger.info(f"Starting scrape: {base_search_url}")
    logger.info(f"Pagination: DYNAMIC (will detect total pages automatically)")
    
    # Collect job data during browser session
    jobs_to_save = []
    all_job_ids = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,  # Visible browser for monitoring
            slow_mo=300
        )
        
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        page = context.new_page()
        page.set_default_timeout(60000)
        
        try:
            # === PHASE 1: Collect all job IDs from ALL pages (dynamic) ===
            logger.info("\n" + "="*60)
            logger.info("PHASE 1: Collecting job IDs from ALL search pages")
            logger.info("="*60)
            
            total_results = 0
            total_pages = 1
            page_num = 1
            
            while True:
                # Build URL with page parameter
                page_url = f"{base_search_url}&p={page_num}"
                
                if page_num == 1:
                    logger.info(f"\n--- Loading page {page_num} (detecting total...) ---")
                else:
                    logger.info(f"\n--- Loading page {page_num}/{total_pages} ---")
                
                logger.info(f"URL: {page_url}")
                
                page.goto(page_url, wait_until='domcontentloaded')
                time.sleep(2)  # Allow JavaScript to populate dataLayer
                
                # Get total count on first page and calculate total pages
                if page_num == 1:
                    total_results = get_total_results_count(page)
                    if total_results > 0:
                        total_pages = (total_results + 29) // 30  # Ceiling division (30 jobs/page)
                    else:
                        total_pages = 1
                    logger.info(f"📊 Total results: {total_results} → {total_pages} pages to scrape")
                
                # Extract job IDs from this page
                page_job_ids = extract_job_ids_from_datalayer(page)
                
                if not page_job_ids:
                    logger.warning(f"No job IDs found on page {page_num}, trying links...")
                    page_job_ids = extract_job_ids_from_links(page)
                
                if not page_job_ids:
                    logger.info(f"No more jobs on page {page_num}, stopping pagination")
                    break
                
                # Limit jobs per page
                page_job_ids = page_job_ids[:max_jobs_per_page]
                
                # Add unique job IDs
                new_ids = [jid for jid in page_job_ids if jid not in all_job_ids]
                all_job_ids.extend(new_ids)
                
                logger.info(f"Page {page_num}/{total_pages}: Found {len(page_job_ids)} jobs, {len(new_ids)} new (total: {len(all_job_ids)})")
                
                # Check if we've reached the last page
                if page_num >= total_pages:
                    logger.info("✅ All pages scraped!")
                    break
                
                # Check if this was a partial page (last page indicator)
                if len(page_job_ids) < 30:
                    logger.info("Last page reached (fewer than 30 jobs)")
                    break
                
                page_num += 1
            
            logger.info(f"\n📦 Total unique job IDs collected: {len(all_job_ids)}")
            
            if not all_job_ids:
                logger.error("No job IDs found across all pages!")
                browser.close()
                return 0
            
            # === PHASE 2: Visit each job page and extract details ===
            logger.info("\n" + "="*60)
            logger.info("PHASE 2: Extracting job details")
            logger.info("="*60)
            
            for i, job_id in enumerate(all_job_ids):
                logger.info(f"\n{'='*50}")
                logger.info(f"Processing job {i + 1}/{len(all_job_ids)}: {job_id}")
                logger.info(f"{'='*50}")
                
                try:
                    # Navigate to job detail page
                    job_url = f"https://www.hellowork.com/fr-fr/emplois/{job_id}.html"
                    page.goto(job_url, wait_until='domcontentloaded')
                    time.sleep(2)
                    
                    # Parse JSON-LD data
                    job_posting = parse_json_ld_job_posting(page)
                    
                    if not job_posting:
                        logger.warning(f"No JobPosting JSON-LD found for {job_id}, skipping")
                        continue
                    
                    # Extract normalized data
                    job_data = extract_job_data(job_posting, job_id)
                    
                    logger.info(f"  Title: {job_data['title']}")
                    logger.info(f"  Company: {job_data['company']}")
                    logger.info(f"  Location: {job_data['location']}")
                    logger.info(f"  DirectApply: {job_data['direct_apply']}")
                    
                    # Determine application URL and status
                    is_external = not job_data['direct_apply']
                    application_url = job_data['url']  # Use the canonical URL from JSON-LD
                    
                    if is_external:
                        logger.info("  Type: External (recruiter site)")
                        initial_status = 'external'
                    else:
                        logger.info("  Type: Direct HelloWork application")
                        initial_status = 'new'
                    
                    # Store for database insertion
                    jobs_to_save.append({
                        'filter_id': filter_id,
                        'offer_id': job_id,
                        'title': job_data['title'],
                        'company': job_data['company'],
                        'location': job_data['location'],
                        'description': job_data['description'],
                        'application_url': application_url,
                        'is_external': is_external,
                        'status': initial_status
                    })
                    
                    logger.info(f"  ✓ Collected successfully")
                    
                except Exception as e:
                    logger.error(f"Error processing job {job_id}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Scraping error: {e}")
            
        finally:
            browser.close()
            logger.info("Browser closed")
    
    # Save to database within Flask app context
    new_jobs_count = 0
    logger.info(f"\nSaving {len(jobs_to_save)} jobs to database...")
    
    with app.app_context():
        for job_data in jobs_to_save:
            try:
                # Check for duplicates
                existing = JobOffer.query.filter_by(offer_id=job_data['offer_id']).first()
                if existing:
                    logger.info(f"  Skipping duplicate: {job_data['offer_id']}")
                    continue
                
                new_offer = JobOffer(
                    filter_id=job_data['filter_id'],
                    offer_id=job_data['offer_id'],
                    title=job_data['title'],
                    company=job_data['company'],
                    location=job_data['location'],
                    description=job_data['description'],
                    application_url=job_data['application_url'],
                    is_external=job_data['is_external'],
                    status=job_data['status']
                )
                
                db.session.add(new_offer)
                db.session.commit()
                new_jobs_count += 1
                logger.info(f"  ✓ Saved: {job_data['title']}")
                
            except Exception as e:
                logger.error(f"  ✗ Failed to save {job_data['offer_id']}: {e}")
                db.session.rollback()
    
    logger.info(f"\n{'='*50}")
    logger.info(f"SCRAPING COMPLETE: {new_jobs_count} new jobs saved")
    logger.info(f"{'='*50}")
    
    return new_jobs_count
