Inventory Management System

Run the app from login.py.

Default login accounts:
Admin: admin@example.com / admin123
Employee: jane@example.com / emp123

Database:
- MySQL host: localhost
- MySQL user: root
- MySQL password used by the app: 1234
- Database name: inventory_system

The app creates the database and tables automatically when login.py opens.
If you prefer to create it manually, import database.sql into MySQL.

Required Python packages:
pip install pymysql tkcalendar

Role behavior:
- Admin login opens dashboard.py.
- Employee login opens sales.py, the billing page similar to the screenshot.
- Admin Sales button opens admin_sales.py, a customer bill and sales analysis page.

Completed parts:
- Login page
- Admin dashboard routing
- Tax settings page
- Employee sales/billing page
- Admin sales analysis page
- Bill generation with tax and discount
- Saved sales and sales items tables
- Stock quantity is reduced after generating a bill
- Logout and Exit buttons
