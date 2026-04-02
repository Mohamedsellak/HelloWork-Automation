from playwright.sync_api import sync_playwright
from app import db
from datetime import datetime
import time

def auto_apply_direct_jobs(jobs):
    """
    Automatically apply to direct HelloWork job offers.
    Jobs must have is_external=False and status='new'
    
    Returns dict with counts: applied, waiting, failed
    """
    
    result = {
        'applied': 0,
        'waiting': 0,
        'failed': 0
    }
    
    if not jobs:
        return result
    
    print(f"Starting auto-apply for {len(jobs)} direct jobs...")
    
    with sync_playwright() as p:
        # Launch browser in visible mode
        browser = p.chromium.launch(
            headless=False,
            slow_mo=500  # 500ms delay between actions
        )
        
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080}
        )
        
        page = context.new_page()
        page.set_default_timeout(60000)  # 60 seconds timeout
        
        try:
            for job in jobs:
                try:
                    print(f"\n--- Processing: {job.title} ---")
                    print(f"URL: {job.application_url}")
                    
                    # Navigate to the job offer page
                    page.goto(job.application_url, wait_until='domcontentloaded')
                    time.sleep(3)
                    
                    # Find and click the apply button
                    apply_button = page.query_selector('[data-cy="applyButton"]')
                    
                    if not apply_button:
                        print("⚠ Apply button not found, marking as failed")
                        job.status = 'failed'
                        db.session.commit()
                        result['failed'] += 1
                        continue
                    
                    # Check if button redirects to external site
                    button_text = apply_button.text_content().strip().lower()
                    if 'site' in button_text and 'recruteur' in button_text:
                        print("⚠ This is actually an external application, skipping")
                        job.is_external = True
                        job.status = 'external'
                        db.session.commit()
                        result['failed'] += 1
                        continue
                    
                    print("Clicking first apply button...")
                    apply_button.click()
                    time.sleep(3)
                    
                    # Look for the second apply button (in the application form)
                    # The form should be auto-filled since user is logged in
                    second_apply = None
                    
                    # Try different selectors for the second apply button
                    selectors = [
                        'button[type="submit"]:has-text("Postuler")',
                        'button:has-text("Postuler")',
                        '[data-cy="submitApplication"]',
                        'button.btn-primary:has-text("Postuler")'
                    ]
                    
                    for selector in selectors:
                        try:
                            second_apply = page.query_selector(selector)
                            if second_apply:
                                print(f"Found second apply button with selector: {selector}")
                                break
                        except:
                            continue
                    
                    if second_apply:
                        print("Clicking second apply button to submit application...")
                        second_apply.click()
                        time.sleep(3)
                        
                        # Check for success indicators
                        # Look for success message or confirmation
                        success_indicators = [
                            'text="Votre candidature a été envoyée"',
                            'text="Candidature envoyée"',
                            'text="Votre candidature est bien enregistre"',
                            '.alert-success',
                            '.success-message'
                        ]
                        
                        success = False
                        for indicator in success_indicators:
                            try:
                                if page.query_selector(indicator):
                                    success = True
                                    break
                            except:
                                continue
                        
                        if success:
                            print("✅ Application submitted successfully!")
                            job.status = 'applied'
                            job.applied_at = datetime.utcnow()
                            result['applied'] += 1
                        else:
                            print("⏳ Application may be pending review")
                            job.status = 'waiting'
                            result['waiting'] += 1
                        
                        db.session.commit()
                        
                    else:
                        print("⚠ Second apply button not found, marking as waiting")
                        job.status = 'waiting'
                        db.session.commit()
                        result['waiting'] += 1
                    
                except Exception as e:
                    print(f"❌ Error applying to job: {e}")
                    job.status = 'failed'
                    db.session.commit()
                    result['failed'] += 1
                    continue
            
            print(f"\n=== Auto-apply completed! ===")
            print(f"Applied: {result['applied']}")
            print(f"Waiting: {result['waiting']}")
            print(f"Failed: {result['failed']}")
            
            return result
            
        except Exception as e:
            print(f"Error during auto-apply: {e}")
            return result
            
        finally:
            browser.close()
