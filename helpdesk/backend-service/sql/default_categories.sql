-- Default Categories for HelpDesk360

INSERT INTO categories (category_id, name, description, icon, is_active, parent_category_id, auto_assign_group_id) VALUES
    (gen_random_uuid(), 'Hardware', 'Hardware related issues - Desktop, Laptop, Printer, etc.', 'computer', 'true', NULL, NULL),
    (gen_random_uuid(), 'Software', 'Software installation, licensing, and issues', 'apps', 'true', NULL, NULL),
    (gen_random_uuid(), 'Network', 'Network connectivity, VPN, Wi-Fi issues', 'wifi', 'true', NULL, NULL),
    (gen_random_uuid(), 'Email', 'Email access, configuration, and issues', 'email', 'true', NULL, NULL),
    (gen_random_uuid(), 'Access Request', 'Access to applications, systems, or data', 'lock', 'true', NULL, NULL),
    (gen_random_uuid(), 'Password Reset', 'Password reset and account unlock requests', 'vpn_key', 'true', NULL, NULL),
    (gen_random_uuid(), 'Account Management', 'User account creation, modification, or deletion', 'account_circle', 'true', NULL, NULL),
    (gen_random_uuid(), 'Peripheral Devices', 'Mouse, keyboard, monitor, and other peripherals', 'devices', 'true', NULL, NULL),
    (gen_random_uuid(), 'Mobile Devices', 'Smartphones, tablets, and mobile device management', 'phone_iphone', 'true', NULL, NULL),
    (gen_random_uuid(), 'Performance Issues', 'System slowness and performance problems', 'speed', 'true', NULL, NULL),
    (gen_random_uuid(), 'Security', 'Security incidents, virus, malware', 'security', 'true', NULL, NULL),
    (gen_random_uuid(), 'Printing', 'Printer setup, configuration, and issues', 'print', 'true', NULL, NULL),
    (gen_random_uuid(), 'Backup & Recovery', 'Data backup and recovery requests', 'backup', 'true', NULL, NULL),
    (gen_random_uuid(), 'Application Support', 'Support for specific applications', 'extension', 'true', NULL, NULL),
    (gen_random_uuid(), 'Training Request', 'IT training and documentation requests', 'school', 'true', NULL, NULL),
    (gen_random_uuid(), 'Other', 'Other issues not categorized above', 'help', 'true', NULL, NULL)
ON CONFLICT DO NOTHING;

-- Insert subcategories for Hardware
WITH hardware_cat AS (
    SELECT category_id FROM categories WHERE name = 'Hardware' LIMIT 1
)
INSERT INTO categories (category_id, name, description, parent_category_id, is_active) 
SELECT 
    gen_random_uuid(),
    subcategory.name,
    subcategory.description,
    hardware_cat.category_id,
    'true'
FROM hardware_cat
CROSS JOIN (
    VALUES 
        ('Desktop', 'Desktop computer issues'),
        ('Laptop', 'Laptop computer issues'),
        ('Printer', 'Printer related issues'),
        ('Scanner', 'Scanner related issues'),
        ('Monitor', 'Display and monitor issues'),
        ('Hardware Installation', 'New hardware installation requests')
) AS subcategory(name, description)
ON CONFLICT DO NOTHING;

-- Insert subcategories for Software
WITH software_cat AS (
    SELECT category_id FROM categories WHERE name = 'Software' LIMIT 1
)
INSERT INTO categories (category_id, name, description, parent_category_id, is_active) 
SELECT 
    gen_random_uuid(),
    subcategory.name,
    subcategory.description,
    software_cat.category_id,
    'true'
FROM software_cat
CROSS JOIN (
    VALUES 
        ('Software Installation', 'New software installation'),
        ('Software License', 'Software licensing issues'),
        ('Software Update', 'Software update requests'),
        ('Application Error', 'Application errors and crashes'),
        ('Microsoft Office', 'MS Office related issues')
) AS subcategory(name, description)
ON CONFLICT DO NOTHING;

-- Insert subcategories for Network
WITH network_cat AS (
    SELECT category_id FROM categories WHERE name = 'Network' LIMIT 1
)
INSERT INTO categories (category_id, name, description, parent_category_id, is_active) 
SELECT 
    gen_random_uuid(),
    subcategory.name,
    subcategory.description,
    network_cat.category_id,
    'true'
FROM network_cat
CROSS JOIN (
    VALUES 
        ('Internet Connectivity', 'Internet connection issues'),
        ('VPN Access', 'VPN connection and access'),
        ('Wi-Fi Issues', 'Wireless network problems'),
        ('Network Drive', 'Network drive access issues'),
        ('Remote Access', 'Remote desktop and access issues')
) AS subcategory(name, description)
ON CONFLICT DO NOTHING;
