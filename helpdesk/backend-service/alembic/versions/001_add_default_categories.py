"""Add default categories

Revision ID: 001_categories
Revises: 
Create Date: 2025-01-29 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

# revision identifiers, used by Alembic.
revision = '001_categories'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Create categories table if not exists
    op.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            category_id UUID PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            parent_category_id UUID,
            description TEXT,
            auto_assign_group_id UUID,
            is_active VARCHAR(10) DEFAULT 'true',
            icon VARCHAR(50)
        )
    """)
    
    # Insert default categories
    categories = [
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Hardware',
            'description': 'Hardware related issues - Desktop, Laptop, Printer, etc.',
            'icon': 'computer'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Software',
            'description': 'Software installation, licensing, and issues',
            'icon': 'apps'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Network',
            'description': 'Network connectivity, VPN, Wi-Fi issues',
            'icon': 'wifi'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Email',
            'description': 'Email access, configuration, and issues',
            'icon': 'email'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Access Request',
            'description': 'Access to applications, systems, or data',
            'icon': 'lock'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Password Reset',
            'description': 'Password reset and account unlock requests',
            'icon': 'vpn_key'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Account Management',
            'description': 'User account creation, modification, or deletion',
            'icon': 'account_circle'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Peripheral Devices',
            'description': 'Mouse, keyboard, monitor, and other peripherals',
            'icon': 'devices'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Mobile Devices',
            'description': 'Smartphones, tablets, and mobile device management',
            'icon': 'phone_iphone'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Performance Issues',
            'description': 'System slowness and performance problems',
            'icon': 'speed'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Security',
            'description': 'Security incidents, virus, malware',
            'icon': 'security'
        },
        {
            'category_id': str(uuid.uuid4()),
            'name': 'Other',
            'description': 'Other issues not categorized above',
            'icon': 'help'
        }
    ]
    
    # Insert categories
    for cat in categories:
        op.execute(f"""
            INSERT INTO categories (category_id, name, description, icon, is_active)
            VALUES ('{cat['category_id']}'::UUID, '{cat['name']}', '{cat['description']}', '{cat['icon']}', 'true')
            ON CONFLICT (category_id) DO NOTHING
        """)

def downgrade():
    # Remove default categories
    op.execute("DELETE FROM categories WHERE name IN ('Hardware', 'Software', 'Network', 'Email', 'Access Request', 'Password Reset', 'Account Management', 'Peripheral Devices', 'Mobile Devices', 'Performance Issues', 'Security', 'Other')")
