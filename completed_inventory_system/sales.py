import os
import subprocess
import sys
from datetime import datetime
from tkinter import *
from tkinter import ttk, messagebox

from db import initialize_database, get_connection

APP_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(APP_DIR)
TAX_PERCENT = 10.0
cart = []
selected_product = None


def money(value):
    return f"{float(value):.2f}"


def load_tax():
    global TAX_PERCENT
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT tax_percent FROM tax_settings WHERE id = 1")
    row = cursor.fetchone()
    cursor.close()
    connection.close()
    TAX_PERCENT = float(row[0]) if row else 10.0


def load_products(search_text=""):
    query = """SELECT id, name, price, quantity,
        CASE
            WHEN price >= 10000 THEN 10
            WHEN price >= 1000 THEN 5
            ELSE 2
        END AS discount
        FROM product_data
        WHERE status = 'Active'"""
    params = ()
    if search_text:
        query += " AND name LIKE %s"
        params = (f"%{search_text}%",)
    query += " ORDER BY id"

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    cursor.close()
    connection.close()

    product_tree.delete(*product_tree.get_children())
    for row in rows:
        product_tree.insert("", END, values=row)


def select_product(event=None):
    global selected_product
    selected = product_tree.selection()
    if not selected:
        return
    values = product_tree.item(selected[0])["values"]
    selected_product = {
        "id": int(values[0]),
        "name": values[1],
        "price": float(values[2]),
        "stock": int(values[3]),
        "discount": float(values[4]),
    }
    product_name_var.set(selected_product["name"])
    price_var.set(money(selected_product["price"]))
    stock_var.set(f"In stock: {selected_product['stock']}")
    qty_entry.delete(0, END)
    qty_entry.insert(0, "1")


def refresh_cart():
    cart_tree.delete(*cart_tree.get_children())
    for item in cart:
        cart_tree.insert(
            "",
            END,
            values=(
                item["id"],
                item["name"],
                item["qty"],
                money(item["price"]),
                f"{item['discount']}%",
                money(item["final"]),
            ),
        )
    cart_title.config(text=f"My Cart  Total Products: {len(cart)}")
    update_totals()


def add_to_cart():
    if not selected_product:
        messagebox.showerror("Error", "Please select a product")
        return
    try:
        qty = int(qty_entry.get())
        if qty <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Please enter a valid quantity")
        return
    if qty > selected_product["stock"]:
        messagebox.showerror("Error", "Quantity is more than available stock")
        return

    for item in cart:
        if item["id"] == selected_product["id"]:
            new_qty = item["qty"] + qty
            if new_qty > selected_product["stock"]:
                messagebox.showerror("Error", "Quantity is more than available stock")
                return
            item["qty"] = new_qty
            item["discount_amount"] = item["price"] * new_qty * item["discount"] / 100
            item["final"] = item["price"] * new_qty - item["discount_amount"]
            refresh_cart()
            return

    discount_amount = (
        selected_product["price"] * qty * selected_product["discount"] / 100
    )
    cart.append(
        {
            "id": selected_product["id"],
            "name": selected_product["name"],
            "price": selected_product["price"],
            "qty": qty,
            "discount": selected_product["discount"],
            "discount_amount": discount_amount,
            "final": selected_product["price"] * qty - discount_amount,
        }
    )
    refresh_cart()


def clear_cart():
    cart.clear()
    refresh_cart()
    bill_text.delete("1.0", END)


def update_totals():
    bill_amount = sum(item["price"] * item["qty"] for item in cart)
    discount = sum(item["discount_amount"] for item in cart)
    tax_amount = bill_amount * TAX_PERCENT / 100
    net_pay = bill_amount - discount + tax_amount
    bill_amount_var.set(money(bill_amount))
    tax_var.set(f"{money(TAX_PERCENT)}%")
    net_pay_var.set(money(net_pay))
    return bill_amount, discount, tax_amount, net_pay


def generate_bill():
    if not customer_name_var.get().strip() or not contact_var.get().strip():
        messagebox.showerror("Error", "Please enter customer details")
        return
    if not cart:
        messagebox.showerror("Error", "Please add products to cart")
        return

    bill_amount, discount, tax_amount, net_pay = update_totals()
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """INSERT INTO sales_data
            (customer_name, contact, bill_amount, discount_amount, tax_percent,
            tax_amount, net_pay, sale_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())""",
            (
                customer_name_var.get().strip(),
                contact_var.get().strip(),
                bill_amount,
                discount,
                TAX_PERCENT,
                tax_amount,
                net_pay,
            ),
        )
        bill_no = cursor.lastrowid
        for item in cart:
            cursor.execute(
                """INSERT INTO sales_items
                (bill_no, product_id, product_name, quantity, price,
                discount_percent, discount_amount, final_price)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (
                    bill_no,
                    item["id"],
                    item["name"],
                    item["qty"],
                    item["price"],
                    item["discount"],
                    item["discount_amount"],
                    item["final"],
                ),
            )
            cursor.execute(
                "UPDATE product_data SET quantity = quantity - %s WHERE id = %s",
                (item["qty"], item["id"]),
            )
        connection.commit()
    except Exception as exc:
        connection.rollback()
        messagebox.showerror("Error", f"Unable to save sale: {exc}")
        return
    finally:
        cursor.close()
        connection.close()

    build_bill_text(bill_no, bill_amount, discount, tax_amount, net_pay)
    load_products()
    messagebox.showinfo("Success", "Bill generated and sale saved")


def build_bill_text(bill_no, bill_amount, discount, tax_amount, net_pay):
    bill_text.delete("1.0", END)
    now = datetime.now()
    lines = [
        "StockApp-Inventory".center(66),
        "Phone No. 7905112734, Lucknow, 226026".center(66),
        "=" * 66,
        f"Customer Name: {customer_name_var.get().strip()}",
        f"Phone no: {contact_var.get().strip()}",
        f"Bill no: {bill_no:<18} Date: {now.strftime('%d/%m/%Y')}",
        "=" * 66,
        f"{'Name':<18}{'Qty':<7}{'Price':<12}{'Discount':<14}{'Final Price':<12}",
        "=" * 66,
    ]
    for item in cart:
        lines.append(
            f"{item['name'][:17]:<18}{item['qty']:<7}{money(item['price']):<12}"
            f"{item['discount']}%={money(item['discount_amount']):<9}{money(item['final']):<12}"
        )
    lines.extend(
        [
            "=" * 66,
            f"Bill Amount      {money(bill_amount)}",
            f"Total Discount   {money(discount)}",
            f"Tax              {money(tax_amount)}",
            f"Net Pay          {money(net_pay)}",
            "=" * 66,
        ]
    )
    bill_text.insert("1.0", "\n".join(lines))


def print_bill():
    if not bill_text.get("1.0", END).strip():
        messagebox.showerror("Error", "Please generate a bill first")
        return
    filename = os.path.join(APP_DIR, "last_bill.txt")
    with open(filename, "w", encoding="utf-8") as file:
        file.write(bill_text.get("1.0", END))
    messagebox.showinfo("Printed", f"Bill saved as {filename}")


def logout():
    subprocess.Popen([sys.executable, os.path.join(APP_DIR, "login.py")])
    window.destroy()


def press(value):
    current = calc_var.get()
    if value == "Clear":
        calc_var.set("0")
    elif value == "Ans":
        try:
            calc_var.set(str(eval(current, {"__builtins__": None}, {})))
        except Exception:
            calc_var.set("Error")
    else:
        calc_var.set(value if current in ("0", "Error") else current + value)


initialize_database()
load_tax()

window = Tk()
window.title("Inventory Management System")
window.state("zoomed")
window.configure(bg="white")

user_name = os.environ.get("IMS_USER_NAME", "Employee")
header_icon = PhotoImage(file=os.path.join(APP_DIR, "inventory.png")).subsample(6, 6)

Label(
    window,
    image=header_icon,
    compound=LEFT,
    text="Inventory Management System",
    font=("Times New Roman", 35, "bold"),
    bg="#000033",
    fg="white",
    padx=25,
).place(relx=0, rely=0, relwidth=1, relheight=0.1)
Button(
    window,
    text="Logout",
    command=logout,
    font=("Times New Roman", 16, "bold"),
    bg="#15577e",
    fg="white",
    bd=4,
).place(relx=0.88, rely=0.02, relwidth=0.1, relheight=0.06)
subtitle = Label(
    window,
    text=f"Welcome {user_name}                 Date: {datetime.now().strftime('%d/%m/%Y')}                 Time: {datetime.now().strftime('%I:%M %p')}",
    font=("Times New Roman", 16, "bold"),
    bg="#536c76",
    fg="white",
)
subtitle.place(relx=0, rely=0.1, relwidth=1, relheight=0.045)

product_frame = LabelFrame(
    window,
    text="All Products",
    font=("Times New Roman", 16, "bold"),
    bg="white",
    fg="#0f5b86",
)
product_frame.place(relx=0.01, rely=0.16, relwidth=0.27, relheight=0.78)
Label(
    product_frame, text="Product Name", font=("Times New Roman", 14, "bold"), bg="white"
).place(relx=0.07, rely=0.04)
search_entry = Entry(product_frame, font=("Times New Roman", 13), bg="lightyellow")
search_entry.place(relx=0.45, rely=0.04, relwidth=0.45, relheight=0.05)
Button(
    product_frame,
    text="Search",
    command=lambda: load_products(search_entry.get()),
    font=("Times New Roman", 12, "bold"),
    bg="#0f5b86",
    fg="white",
).place(relx=0.24, rely=0.11, relwidth=0.22, relheight=0.06)
Button(
    product_frame,
    text="Show All",
    command=lambda: load_products(),
    font=("Times New Roman", 12, "bold"),
    bg="#0f5b86",
    fg="white",
).place(relx=0.52, rely=0.11, relwidth=0.24, relheight=0.06)

product_tree = ttk.Treeview(
    product_frame, columns=("id", "name", "price", "stock", "discount"), show="headings"
)
for col, title, width in [
    ("id", "ID", 45),
    ("name", "Name", 160),
    ("price", "Price", 90),
    ("stock", "Stock", 80),
    ("discount", "Discount (%)", 100),
]:
    product_tree.heading(col, text=title)
    product_tree.column(col, width=width, anchor=CENTER)
product_tree.place(relx=0.01, rely=0.21, relwidth=0.96, relheight=0.76)
product_tree.bind("<ButtonRelease-1>", select_product)

customer_frame = LabelFrame(
    window,
    text="Customer Details",
    font=("Times New Roman", 16, "bold"),
    bg="white",
    fg="#0f5b86",
)
customer_frame.place(relx=0.29, rely=0.16, relwidth=0.36, relheight=0.12)
customer_name_var = StringVar()
contact_var = StringVar()
Label(
    customer_frame, text="Name", font=("Times New Roman", 14, "bold"), bg="white"
).place(relx=0.03, rely=0.28)
Entry(
    customer_frame,
    textvariable=customer_name_var,
    font=("Times New Roman", 13),
    bg="lightyellow",
).place(relx=0.16, rely=0.26, relwidth=0.28)
Label(
    customer_frame, text="Contact No.", font=("Times New Roman", 14, "bold"), bg="white"
).place(relx=0.50, rely=0.28)
Entry(
    customer_frame,
    textvariable=contact_var,
    font=("Times New Roman", 13),
    bg="lightyellow",
).place(relx=0.70, rely=0.26, relwidth=0.26)

calc_frame = LabelFrame(
    window, text="Calculator", font=("Times New Roman", 16, "bold"), bg="white"
)
calc_frame.place(relx=0.29, rely=0.30, relwidth=0.16, relheight=0.40)
calc_var = StringVar(value="0")
Entry(
    calc_frame,
    textvariable=calc_var,
    font=("Times New Roman", 18, "bold"),
    justify=RIGHT,
).pack(fill=X, padx=4, pady=4)
buttons = [
    ("7", "8", "9", "+"),
    ("4", "5", "6", "-"),
    ("1", "2", "3", "*"),
    ("Ans", "Clear", "0", "/"),
]
for r, row in enumerate(buttons):
    for c, val in enumerate(row):
        Button(
            calc_frame,
            text=val,
            command=lambda v=val: press(v),
            font=("Times New Roman", 14, "bold"),
        ).place(relx=c * 0.25, rely=0.18 + r * 0.205, relwidth=0.25, relheight=0.205)

cart_frame = LabelFrame(
    window, text="", font=("Times New Roman", 15, "bold"), bg="white"
)
cart_frame.place(relx=0.46, rely=0.30, relwidth=0.19, relheight=0.40)
cart_title = Label(
    cart_frame,
    text="My Cart  Total Products: 0",
    font=("Times New Roman", 14, "bold"),
    bg="white",
)
cart_title.pack(fill=X)
cart_tree = ttk.Treeview(
    cart_frame,
    columns=("id", "name", "qty", "price", "discount", "final"),
    show="headings",
)
for col, title in [
    ("id", "ID"),
    ("name", "Name"),
    ("qty", "Qty"),
    ("price", "Price"),
    ("discount", "Disc"),
    ("final", "Final"),
]:
    cart_tree.heading(col, text=title)
    cart_tree.column(col, width=75, anchor=CENTER)
cart_tree.pack(fill=BOTH, expand=True)

entry_frame = Frame(window, bg="white", bd=2, relief="groove")
entry_frame.place(relx=0.29, rely=0.73, relwidth=0.36, relheight=0.16)
product_name_var = StringVar()
price_var = StringVar()
stock_var = StringVar(value="In stock: 0")
Label(
    entry_frame, text="Product Name", font=("Times New Roman", 14, "bold"), bg="white"
).place(relx=0.03, rely=0.08)
Label(
    entry_frame, text="Price", font=("Times New Roman", 14, "bold"), bg="white"
).place(relx=0.36, rely=0.08)
Label(
    entry_frame, text="Quantity", font=("Times New Roman", 14, "bold"), bg="white"
).place(relx=0.68, rely=0.08)
Entry(
    entry_frame,
    textvariable=product_name_var,
    font=("Times New Roman", 12),
    state="readonly",
).place(relx=0.03, rely=0.35, relwidth=0.28)
Entry(
    entry_frame, textvariable=price_var, font=("Times New Roman", 12), state="readonly"
).place(relx=0.36, rely=0.35, relwidth=0.28)
qty_entry = Entry(entry_frame, font=("Times New Roman", 12), bg="lightyellow")
qty_entry.place(relx=0.68, rely=0.35, relwidth=0.28)
Label(
    entry_frame,
    textvariable=stock_var,
    font=("Times New Roman", 14, "bold"),
    bg="white",
).place(relx=0.10, rely=0.70)
Button(
    entry_frame,
    text="Clear",
    command=clear_cart,
    font=("Times New Roman", 13, "bold"),
    bg="#0f5b86",
    fg="white",
).place(relx=0.36, rely=0.66, relwidth=0.25, relheight=0.25)
Button(
    entry_frame,
    text="Add/Update Cart",
    command=add_to_cart,
    font=("Times New Roman", 13, "bold"),
    bg="#0f5b86",
    fg="white",
).place(relx=0.66, rely=0.66, relwidth=0.30, relheight=0.25)

bill_frame = LabelFrame(
    window,
    text="Customer Billing Area",
    font=("Times New Roman", 16, "bold"),
    bg="white",
    fg="#0f5b86",
)
bill_frame.place(relx=0.665, rely=0.16, relwidth=0.33, relheight=0.55)
bill_text = Text(bill_frame, font=("Courier New", 10), bg="lightyellow")
bill_text.pack(fill=BOTH, expand=True, padx=6, pady=6)

bill_amount_var = StringVar(value="0.00")
tax_var = StringVar(value=f"{money(TAX_PERCENT)}%")
net_pay_var = StringVar(value="0.00")
for i, (label, var) in enumerate(
    [("Bill Amount", bill_amount_var), ("Tax", tax_var), ("Net Pay", net_pay_var)]
):
    frame = Frame(window, bg="#536c76")
    frame.place(relx=0.68 + i * 0.105, rely=0.74, relwidth=0.10, relheight=0.08)
    Label(
        frame,
        text=label,
        font=("Times New Roman", 13, "bold"),
        bg="#536c76",
        fg="white",
    ).pack()
    Label(
        frame,
        textvariable=var,
        font=("Times New Roman", 13, "bold"),
        bg="#536c76",
        fg="white",
    ).pack()

Button(
    window,
    text="Generate Bill",
    command=generate_bill,
    font=("Times New Roman", 13, "bold"),
    bg="#0f5b86",
    fg="white",
).place(relx=0.68, rely=0.84, relwidth=0.10, relheight=0.07)
Button(
    window,
    text="Print",
    command=print_bill,
    font=("Times New Roman", 13, "bold"),
    bg="#0f5b86",
    fg="white",
).place(relx=0.785, rely=0.84, relwidth=0.10, relheight=0.07)
Button(
    window,
    text="Clear All",
    command=clear_cart,
    font=("Times New Roman", 13, "bold"),
    bg="#0f5b86",
    fg="white",
).place(relx=0.89, rely=0.84, relwidth=0.10, relheight=0.07)

load_products()
window.mainloop()
