import pymysql

DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "1234"
DB_NAME = "inventory_system"


def get_connection(database=True):
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        passwd=DB_PASSWORD,
        database=DB_NAME if database else None,
    )


def initialize_database():
    connection = get_connection(database=False)
    cursor = connection.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    cursor.execute(f"USE {DB_NAME}")

    cursor.execute("""CREATE TABLE IF NOT EXISTS employees_data (
            empid INT PRIMARY KEY,
            name VARCHAR(50),
            email VARCHAR(50),
            gender VARCHAR(10),
            dob VARCHAR(20),
            contact VARCHAR(20),
            employment_type VARCHAR(20),
            work_shift VARCHAR(50),
            education VARCHAR(20),
            address TEXT,
            doj VARCHAR(20),
            salary VARCHAR(20),
            user_type VARCHAR(20),
            password VARCHAR(20)
        )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS supplier_data (
            invoice INT PRIMARY KEY,
            name VARCHAR(100),
            contact VARCHAR(20),
            description TEXT
        )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS category_data (
            id VARCHAR(10) PRIMARY KEY,
            name VARCHAR(100),
            description TEXT
        )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS product_data (
            id INT PRIMARY KEY,
            category VARCHAR(100),
            supplier VARCHAR(100),
            name VARCHAR(100),
            price DECIMAL(10, 2),
            quantity INT,
            status VARCHAR(50)
        )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS tax_settings (
            id INT PRIMARY KEY,
            tax_percent DECIMAL(5, 2) NOT NULL
        )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS sales_data (
            bill_no INT AUTO_INCREMENT PRIMARY KEY,
            customer_name VARCHAR(100),
            contact VARCHAR(20),
            bill_amount DECIMAL(10, 2),
            discount_amount DECIMAL(10, 2),
            tax_percent DECIMAL(5, 2),
            tax_amount DECIMAL(10, 2),
            net_pay DECIMAL(10, 2),
            sale_date DATETIME
        )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS sales_items (
            id INT AUTO_INCREMENT PRIMARY KEY,
            bill_no INT,
            product_id INT,
            product_name VARCHAR(100),
            quantity INT,
            price DECIMAL(10, 2),
            discount_percent DECIMAL(5, 2),
            discount_amount DECIMAL(10, 2),
            final_price DECIMAL(10, 2),
            FOREIGN KEY (bill_no) REFERENCES sales_data(bill_no)
        )""")

    cursor.execute(
        "INSERT IGNORE INTO tax_settings (id, tax_percent) VALUES (1, 10.00)"
    )
    cursor.execute("""INSERT INTO employees_data
        VALUES (1, 'Admin User', 'admin@example.com', 'Other', '01-01-2000',
        '0000000000', 'Full-time', 'Morning(7:00 AM - 3:00 PM)', 'Bachelor',
        'Main Office', '01-01-2024', '0', 'Admin', 'admin123')
        ON DUPLICATE KEY UPDATE
        name = 'Admin User',
        email = 'admin@example.com',
        user_type = 'Admin',
        password = 'admin123'""")
    cursor.execute("""INSERT INTO employees_data
        VALUES (2, 'Jane Smith', 'jane@example.com', 'Female', '01-01-2000',
        '1111111111', 'Full-time', 'Morning(7:00 AM - 3:00 PM)', 'Bachelor',
        'Store', '01-01-2024', '0', 'Employee', 'emp123')
        ON DUPLICATE KEY UPDATE
        name = 'Jane Smith',
        email = 'jane@example.com',
        user_type = 'Employee',
        password = 'emp123'""")
    cursor.execute(
        "INSERT IGNORE INTO category_data VALUES ('C1', 'Office', 'Office supplies')"
    )
    cursor.execute(
        "INSERT IGNORE INTO supplier_data VALUES (1001, 'Default Supplier', '0000000000', 'Default supplier')"
    )

    sample_products = [
        (1, "Office", "Default Supplier", "A4 Paper Pack", 500, 40, "Active"),
        (2, "Office", "Default Supplier", "Ballpoint Pens", 200, 80, "Active"),
        (3, "Office", "Default Supplier", "Drill Machine", 3000, 12, "Active"),
        (4, "Office", "Default Supplier", "Office Chair", 3500, 10, "Active"),
        (5, "Office", "Default Supplier", "Smartphone", 15000, 8, "Active"),
        (6, "Office", "Default Supplier", "Car Tyres", 20000, 6, "Active"),
    ]
    cursor.executemany(
        """INSERT IGNORE INTO product_data
        (id, category, supplier, name, price, quantity, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        sample_products,
    )

    connection.commit()
    cursor.close()
    connection.close()


def fetch_one(query, params=None):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params or ())
    row = cursor.fetchone()
    cursor.close()
    connection.close()
    return row


def fetch_all(query, params=None):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params or ())
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows
