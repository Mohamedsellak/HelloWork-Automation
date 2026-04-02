from app import db, SearchFilter
from scraper import scrape_hellowork

def test_scraper():
    """Test the scraper with existing filters"""
    
    # Create app context
    from app import app
    with app.app_context():
        # Get first active filter
        filter_obj = SearchFilter.query.filter_by(is_active=True).first()
        
        if not filter_obj:
            print("No active filters found. Creating a test filter...")
            filter_obj = SearchFilter(
                name='Test Filter - Alternance Informatique',
                keywords='alternance informatique',
                location='Lyon',
                contract_type='Alternance',
                radius=10,
                sort_by='relevance',
                time_filter='w',  # Last week
                is_active=True
            )
            db.session.add(filter_obj)
            db.session.commit()
            print(f"Created filter: {filter_obj.name}")
        else:
            print(f"Using filter: {filter_obj.name}")
        
        # Warning before starting
        print("\n" + "="*60)
        print("The scraper will now open a browser window.")
        print("It will extract job data from HelloWork.")
        print("="*60)
        input("\nPress Enter to start scraping...")
        
        # Run scraper
        print("\nStarting scraper...")
        new_jobs = scrape_hellowork(filter_obj)
        
        print(f"\n{'='*60}")
        print(f"Scraping completed!")
        print(f"New jobs found: {new_jobs}")
        print(f"{'='*60}\n")

if __name__ == '__main__':
    test_scraper()
