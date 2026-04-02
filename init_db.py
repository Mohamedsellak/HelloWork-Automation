#!/usr/bin/env python3
"""
Initialize the HelloWork automation database.
Drops and recreates all tables with the correct schema.
"""

from app import app, db, SearchFilter, JobOffer
import sys

def init_database(confirm=False):
    """Initialize the database, dropping existing tables."""
    
    if not confirm:
        print("⚠️  This will DELETE all existing data!")
        response = input("Are you sure? (yes/no): ")
        if response.lower() != 'yes':
            print("Aborted.")
            sys.exit(0)
    
    with app.app_context():
        print("Dropping all tables...")
        db.drop_all()
        
        print("Creating tables with updated schema...")
        db.create_all()
        
        # Verify schema
        print("\n✅ Database initialized successfully!")
        print("\n📊 Schema verification:")
        
        # Check SearchFilter columns
        print("\nSearchFilter columns:")
        for column in SearchFilter.__table__.columns:
            print(f"  - {column.name}: {column.type}")
        
        # Check JobOffer columns
        print("\nJobOffer columns:")
        for column in JobOffer.__table__.columns:
            print(f"  - {column.name}: {column.type}")
        
        print("\n🎉 Ready to use!")

if __name__ == '__main__':
    # Auto-confirm if --force flag is passed
    force = '--force' in sys.argv
    init_database(confirm=force)
