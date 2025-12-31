#!/usr/bin/env python3
"""
Create Admin User Script for HelpDesk360
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal
from models.user import User, UserRole, UserStatus
from utils.security import get_password_hash
import uuid
from datetime import datetime

def create_admin_user(email, password, first_name, last_name):
    """Create an admin user"""
    db = SessionLocal()
    
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == email).first()
        
        if existing_user:
            print(f"❌ User with email '{email}' already exists!")
            return False
        
        # Create admin user
        admin = User(
            user_id=uuid.uuid4(),
            email=email,
            password_hash=get_password_hash(password),
            first_name=first_name,
            last_name=last_name,
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
            created_at=datetime.utcnow()
        )
        
        db.add(admin)
        db.commit()
        db.refresh(admin)
        
        print("\n" + "="*60)
        print("✅ Admin user created successfully!")
        print("="*60)
        print(f"User ID:    {admin.user_id}")
        print(f"Email:      {admin.email}")
        print(f"Name:       {admin.first_name} {admin.last_name}")
        print(f"Role:       {admin.role.value}")
        print(f"Status:     {admin.status.value}")
        print(f"Created:    {admin.created_at}")
        print("="*60)
        print(f"\n🔐 Login Credentials:")
        print(f"   Email:    {email}")
        print(f"   Password: {password}")
        print("="*60 + "\n")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def create_multiple_users():
    """Create multiple test users"""
    users = [
        {
            "email": "admin@helpdesk360.com",
            "password": "Admin@123",
            "first_name": "Admin",
            "last_name": "User",
            "role": UserRole.ADMIN
        },
        {
            "email": "manager@helpdesk360.com",
            "password": "Manager@123",
            "first_name": "Manager",
            "last_name": "User",
            "role": UserRole.MANAGER
        },
        {
            "email": "technician@helpdesk360.com",
            "password": "Tech@123",
            "first_name": "Technician",
            "last_name": "User",
            "role": UserRole.TECHNICIAN
        },
        {
            "email": "user@helpdesk360.com",
            "password": "User@123",
            "first_name": "End",
            "last_name": "User",
            "role": UserRole.END_USER
        }
    ]
    
    db = SessionLocal()
    created_count = 0
    
    try:
        for user_data in users:
            # Check if exists
            existing = db.query(User).filter(User.email == user_data['email']).first()
            
            if existing:
                print(f"⚠️  User {user_data['email']} already exists, skipping...")
                continue
            
            # Create user
            user = User(
                user_id=uuid.uuid4(),
                email=user_data['email'],
                password_hash=get_password_hash(user_data['password']),
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                role=user_data['role'],
                status=UserStatus.ACTIVE,
                created_at=datetime.utcnow()
            )
            
            db.add(user)
            created_count += 1
            print(f"✅ Created {user_data['role'].value}: {user_data['email']}")
        
        db.commit()
        
        print("\n" + "="*60)
        print(f"✅ Created {created_count} users successfully!")
        print("="*60)
        print("\n📋 Login Credentials:")
        print("-"*60)
        for user_data in users:
            print(f"{user_data['role'].value.upper():<15} | {user_data['email']:<30} | {user_data['password']}")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    """Main function"""
    print("\n" + "="*60)
    print("   HelpDesk360 - Admin User Creator")
    print("="*60 + "\n")
    
    print("Choose an option:")
    print("1. Create single admin user (interactive)")
    print("2. Create default admin (admin@helpdesk360.com / Admin@123)")
    print("3. Create all test users (admin, manager, technician, user)")
    print("4. Exit")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == "1":
        # Interactive creation
        print("\n--- Create Admin User ---")
        email = input("Email: ").strip()
        password = input("Password: ").strip()
        first_name = input("First Name: ").strip()
        last_name = input("Last Name: ").strip()
        
        if email and password and first_name and last_name:
            create_admin_user(email, password, first_name, last_name)
        else:
            print("❌ All fields are required!")
    
    elif choice == "2":
        # Create default admin
        create_admin_user(
            "admin@helpdesk360.com",
            "Admin@123",
            "Admin",
            "User"
        )
    
    elif choice == "3":
        # Create all test users
        create_multiple_users()
    
    elif choice == "4":
        print("Goodbye!")
        sys.exit(0)
    
    else:
        print("❌ Invalid choice!")

if __name__ == "__main__":
    main()