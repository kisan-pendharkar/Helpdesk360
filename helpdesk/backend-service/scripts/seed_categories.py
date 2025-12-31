import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import uuid

from app.config import settings
from app.models.ticket import Category

# Database connection
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def seed_categories():
    db = SessionLocal()
    
    try:
        # Check if categories already exist
        existing_count = db.query(Category).count()
        if existing_count > 0:
            print(f"Categories already exist ({existing_count} found). Skipping...")
            return
        
        categories_data = [
            {
                'name': 'Hardware',
                'description': 'Hardware related issues - Desktop, Laptop, Printer, etc.',
                'icon': 'computer',
                'subcategories': [
                    {'name': 'Desktop', 'description': 'Desktop computer issues'},
                    {'name': 'Laptop', 'description': 'Laptop computer issues'},
                    {'name': 'Printer', 'description': 'Printer related issues'},
                    {'name': 'Monitor', 'description': 'Display and monitor issues'},
                ]
            },
            {
                'name': 'Software',
                'description': 'Software installation, licensing, and issues',
                'icon': 'apps',
                'subcategories': [
                    {'name': 'Software Installation', 'description': 'New software installation'},
                    {'name': 'Software License', 'description': 'Software licensing issues'},
                    {'name': 'Application Error', 'description': 'Application errors and crashes'},
                    {'name': 'Microsoft Office', 'description': 'MS Office related issues'},
                ]
            },
            {
                'name': 'Network',
                'description': 'Network connectivity, VPN, Wi-Fi issues',
                'icon': 'wifi',
                'subcategories': [
                    {'name': 'Internet Connectivity', 'description': 'Internet connection issues'},
                    {'name': 'VPN Access', 'description': 'VPN connection and access'},
                    {'name': 'Wi-Fi Issues', 'description': 'Wireless network problems'},
                    {'name': 'Network Drive', 'description': 'Network drive access issues'},
                ]
            },
            {
                'name': 'Email',
                'description': 'Email access, configuration, and issues',
                'icon': 'email',
                'subcategories': [
                    {'name': 'Email Access', 'description': 'Cannot access email'},
                    {'name': 'Email Configuration', 'description': 'Email setup and configuration'},
                    {'name': 'Spam/Phishing', 'description': 'Spam or phishing emails'},
                ]
            },
            {
                'name': 'Access Request',
                'description': 'Access to applications, systems, or data',
                'icon': 'lock'
            },
            {
                'name': 'Password Reset',
                'description': 'Password reset and account unlock requests',
                'icon': 'vpn_key'
            },
            {
                'name': 'Account Management',
                'description': 'User account creation, modification, or deletion',
                'icon': 'account_circle'
            },
            {
                'name': 'Mobile Devices',
                'description': 'Smartphones, tablets, and mobile device management',
                'icon': 'phone_iphone'
            },
            {
                'name': 'Performance Issues',
                'description': 'System slowness and performance problems',
                'icon': 'speed'
            },
            {
                'name': 'Security',
                'description': 'Security incidents, virus, malware',
                'icon': 'security'
            },
            {
                'name': 'Printing',
                'description': 'Printer setup, configuration, and issues',
                'icon': 'print'
            },
            {
                'name': 'Training Request',
                'description': 'IT training and documentation requests',
                'icon': 'school'
            },
            {
                'name': 'Other',
                'description': 'Other issues not categorized above',
                'icon': 'help'
            }
        ]
        
        print("Creating default categories...")
        
        for cat_data in categories_data:
            # Create parent category
            parent_category = Category(
                category_id=uuid.uuid4(),
                name=cat_data['name'],
                description=cat_data['description'],
                icon=cat_data.get('icon'),
                is_active='true'
            )
            db.add(parent_category)
            db.flush()  # Get the ID
            
            print(f"  ✓ Created category: {cat_data['name']}")
            
            # Create subcategories if any
            if 'subcategories' in cat_data:
                for subcat_data in cat_data['subcategories']:
                    subcategory = Category(
                        category_id=uuid.uuid4(),
                        name=subcat_data['name'],
                        description=subcat_data['description'],
                        parent_category_id=parent_category.category_id,
                        is_active='true'
                    )
                    db.add(subcategory)
                    print(f"    ✓ Created subcategory: {subcat_data['name']}")
        
        db.commit()
        print("\n✅ Successfully created all default categories!")
        
        # Print summary
        total_categories = db.query(Category).count()
        parent_categories = db.query(Category).filter(Category.parent_category_id == None).count()
        print(f"\nSummary:")
        print(f"  Total categories: {total_categories}")
        print(f"  Parent categories: {parent_categories}")
        print(f"  Subcategories: {total_categories - parent_categories}")
        
    except Exception as e:
        print(f"❌ Error seeding categories: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("Starting category seeding...\n")
    seed_categories()
