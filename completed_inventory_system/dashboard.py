from datetime import datetime
import os
import subprocess
import sys
from tkinter import *
from tkinter import ttk
from tkcalendar import DateEntry
from employees import employee_form
from product import product_form
from supplier import supplier_form
from category import category_form
from tax_form import tax_form
from admin_sales import admin_sales_form
from db import initialize_database, fetch_one

APP_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(APP_DIR)
initialize_database()


def count_table(table_name):
    try:
        row = fetch_one(f"SELECT COUNT(*) FROM {table_name}")
        return str(row[0]) if row else "0"
    except Exception:
        return "0"


def logout():
    subprocess.Popen([sys.executable, os.path.join(APP_DIR, "login.py")])
    window.destroy()


def open_sales():
    admin_sales_form(window)


window = Tk()
window.title("SYSTEM Project")
window.state("zoomed")
window.configure(bg="white")

# ===== TITLE =====
bg_image = PhotoImage(file="inventory.png")
bg_image = bg_image.subsample(5, 5)

titleLabel = Label(
    window,
    image=bg_image,
    compound=LEFT,
    text="Inventory Management System",
    font=("Times New Roman", 35, "bold"),
    bg="#000033",
    fg="pink",
    border=5,
    relief="groove",
)
titleLabel.place(relx=0, rely=0, relwidth=1, relheight=0.1)

# logout button
logoutButton = Button(
    window,
    text="Logout",
    font=("Times New Roman", 15, "bold"),
    bg="#000033",
    fg="pink",
    border=5,
    relief="groove",
    command=logout,
)
logoutButton.place(relx=0.9, rely=0.02, relwidth=0.08, relheight=0.06)

# ===== SUBTITLE =====
subtitleLabel = Label(
    window,
    text=(
        "Welcome "
        + os.environ.get("IMS_USER_NAME", "admin")
        + " to the Inventory Management System\t\t Date: "
        + datetime.now().strftime("%d-%m-%Y")
        + "\t\t Time: "
        + datetime.now().strftime("%I:%M %p")
    ),
    font=("Times New Roman", 16, "bold"),
    bg="#C5BED1",
    fg="#000000",
)
subtitleLabel.place(relx=0.05, rely=0.12, relwidth=0.9, relheight=0.05)

# ===== LEFT FRAME =====
leftFrame = Frame(window, bg="#C5BED1", border=5, relief="groove")
leftFrame.place(relx=0.05, rely=0.18, relwidth=0.2, relheight=0.82)

# admin text
imageLabel = Label(
    leftFrame,
    text="Admin",
    font=("Times New Roman", 20, "bold"),
    bg="#C5BED1",
    fg="#000033",
)
imageLabel.pack(fill=X, pady=5)

# logo
logoImage = PhotoImage(file="logo.png")
logoImage = logoImage.subsample(5, 6)
imageLabel = Label(leftFrame, image=logoImage, bg="#c5bed1", border=5, relief="groove")
imageLabel.pack(fill=X, pady=5)

# menu
menuLabel = Label(
    leftFrame,
    text="------------Menu------------",
    font=("Times New Roman", 20, "bold"),
    bg="#C5BED1",
    fg="#000033",
    pady=10,
)
menuLabel.pack(fill=X)

# employee
employee_icon = PhotoImage(file="employee.png")
employee_icon = employee_icon.subsample(5, 5)
employeeButton = Button(
    leftFrame,
    text="Employees",
    image=employee_icon,
    compound=LEFT,
    font=("Times New Roman", 15, "bold"),
    bg="#524A87",
    fg="white",
    border=5,
    relief="groove",
    command=lambda: employee_form(window),
    height=40,
)
employeeButton.place(relx=0, rely=0.40, relwidth=1, relheight=0.08)

# supplier
supplier_icon = PhotoImage(file="supplier.png")
supplier_icon = supplier_icon.subsample(5, 5)
supplierButton = Button(
    leftFrame,
    text="Supplier",
    image=supplier_icon,
    compound=LEFT,
    font=("Times New Roman", 15, "bold"),
    bg="#695FA3",
    fg="white",
    border=5,
    relief="groove",
    command=lambda: supplier_form(window),
    height=40,
)
supplierButton.place(relx=0, rely=0.48, relwidth=1, relheight=0.08)

# category
category_icon = PhotoImage(file="category.png")
category_icon = category_icon.subsample(5, 5)
categoryButton = Button(
    leftFrame,
    text="Category",
    image=category_icon,
    compound=LEFT,
    font=("Times New Roman", 15, "bold"),
    bg="#766BB7",
    fg="white",
    border=5,
    relief="groove",
    height=40,
    command=lambda: category_form(window),
)
categoryButton.place(relx=0, rely=0.56, relwidth=1, relheight=0.08)

# product
product_icon = PhotoImage(file="product.png")
product_icon = product_icon.subsample(5, 5)
productButton = Button(
    leftFrame,
    text="Product",
    image=product_icon,
    compound=LEFT,
    font=("Times New Roman", 15, "bold"),
    bg="#7C70CA",
    fg="white",
    border=5,
    relief="groove",
    height=40,
    command=lambda: product_form(window),
)
productButton.place(relx=0, rely=0.64, relwidth=1, relheight=0.08)


# Tax
tax_icon = PhotoImage(file="tax.png")
tax_icon = tax_icon.subsample(20, 20)
taxButton = Button(
    leftFrame,
    text="Tax",
    image=tax_icon,
    compound=LEFT,
    font=("Times New Roman", 15, "bold"),
    bg="#9386E2",
    fg="white",
    border=5,
    relief="groove",
    height=40,
    command=lambda: tax_form(window),
)
taxButton.place(relx=0, rely=0.72, relwidth=1, relheight=0.08)


# sales
sales_icon = PhotoImage(file="sales.png")
sales_icon = sales_icon.subsample(5, 5)
salesButton = Button(
    leftFrame,
    text="Sales",
    image=sales_icon,
    compound=LEFT,
    font=("Times New Roman", 15, "bold"),
    bg="#9386E2",
    fg="white",
    border=5,
    relief="groove",
    height=40,
    command=open_sales,
)
salesButton.place(relx=0, rely=0.8, relwidth=1, relheight=0.08)

# exit
exit_icon = PhotoImage(file="exit.png")
exit_icon = exit_icon.subsample(5, 5)
exitButton = Button(
    leftFrame,
    text="Exit",
    image=exit_icon,
    compound=LEFT,
    font=("Times New Roman", 15, "bold"),
    bg="#9A8CF6",
    fg="white",
    border=5,
    relief="groove",
    height=40,
    command=window.destroy,
)
exitButton.place(relx=0, rely=0.88, relwidth=1, relheight=0.08)

# employee frame
total_emp = Frame(window, bg="#575659", border=5, relief="groove")
total_emp.place(relx=0.36, rely=0.28, relwidth=0.2, relheight=0.2)

total_emp_icon = PhotoImage(file="employee.png")
total_emp_icon = total_emp_icon.subsample(2, 2)
total_emp_icon_label = Label(total_emp, image=total_emp_icon, bg="#575659")
total_emp_icon_label.pack(pady=10)

total_emp_text_label = Label(
    total_emp,
    text="Total Employees",
    bg="#575659",
    fg="white",
    font=("Times New Roman", 15, "bold"),
)
total_emp_text_label.pack()

total_emp_count_label = Label(
    total_emp,
    text=count_table("employees_data"),
    bg="#575659",
    fg="white",
    font=("Times New Roman", 40, "bold"),
)
total_emp_count_label.pack()

# supplier frame
total_sup = Frame(window, bg="#E26C06", border=5, relief="groove")
total_sup.place(relx=0.6, rely=0.28, relwidth=0.2, relheight=0.2)

total_sup_icon = PhotoImage(file="supplier.png")
total_sup_icon = total_sup_icon.subsample(2, 2)
total_sup_icon_label = Label(total_sup, image=total_sup_icon, bg="#E26C06")
total_sup_icon_label.pack(pady=10)

total_sup_text_label = Label(
    total_sup,
    text="Total Suppliers",
    bg="#E26C06",
    fg="white",
    font=("Times New Roman", 15, "bold"),
)
total_sup_text_label.pack()

total_sup_count_label = Label(
    total_sup,
    text=count_table("supplier_data"),
    bg="#E26C06",
    fg="white",
    font=("Times New Roman", 40, "bold"),
)
total_sup_count_label.pack()

# category frame
total_cat = Frame(window, bg="#06BDE2", border=5, relief="groove")
total_cat.place(relx=0.36, rely=0.52, relwidth=0.2, relheight=0.2)

total_cat_icon = PhotoImage(file="category.png")
total_cat_icon = total_cat_icon.subsample(2, 2)
total_cat_icon_label = Label(total_cat, image=total_cat_icon, bg="#06BDE2")
total_cat_icon_label.pack(pady=10)

total_cat_text_label = Label(
    total_cat,
    text="Total Categories",
    bg="#06BDE2",
    fg="white",
    font=("Times New Roman", 15, "bold"),
)
total_cat_text_label.pack()

total_cat_count_label = Label(
    total_cat,
    text=count_table("category_data"),
    bg="#06BDE2",
    fg="white",
    font=("Times New Roman", 40, "bold"),
)
total_cat_count_label.pack()

# product frame
total_prod = Frame(window, bg="#B6CE1A", border=5, relief="groove")
total_prod.place(relx=0.6, rely=0.52, relwidth=0.2, relheight=0.2)

total_prod_icon = PhotoImage(file="product.png")
total_prod_icon = total_prod_icon.subsample(2, 2)
total_prod_icon_label = Label(total_prod, image=total_prod_icon, bg="#B6CE1A")
total_prod_icon_label.pack(pady=10)

total_prod_text_label = Label(
    total_prod,
    text="Total Products",
    bg="#B6CE1A",
    fg="white",
    font=("Times New Roman", 15, "bold"),
)
total_prod_text_label.pack()

total_prod_count_label = Label(
    total_prod,
    text=count_table("product_data"),
    bg="#B6CE1A",
    fg="white",
    font=("Times New Roman", 40, "bold"),
)
total_prod_count_label.pack()

# sales frame
total_sales = Frame(window, bg="#00C82B", border=5, relief="groove")
total_sales.place(relx=0.48, rely=0.76, relwidth=0.2, relheight=0.2)

total_sales_icon = PhotoImage(file="sales.png")
total_sales_icon = total_sales_icon.subsample(2, 2)
total_sales_icon_label = Label(total_sales, image=total_sales_icon, bg="#00C82B")
total_sales_icon_label.pack(pady=10)

total_sales_text_label = Label(
    total_sales,
    text="Total Sales",
    bg="#00C82B",
    fg="white",
    font=("Times New Roman", 15, "bold"),
)
total_sales_text_label.pack()

total_sales_count_label = Label(
    total_sales,
    text=count_table("sales_data"),
    bg="#00C82B",
    fg="white",
    font=("Times New Roman", 40, "bold"),
)
total_sales_count_label.pack()


window.mainloop()
