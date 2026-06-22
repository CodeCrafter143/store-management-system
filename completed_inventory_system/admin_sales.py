import csv
import os
from tkinter import *
from tkinter import ttk, messagebox
from db import initialize_database, get_connection
from homepage import add_home_button

APP_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(APP_DIR)


def money(value):
    return f"{float(value):.2f}"


def fetch_dates():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "SELECT DISTINCT DATE(sale_date) FROM sales_data ORDER BY DATE(sale_date) DESC"
    )
    rows = [str(row[0]) for row in cursor.fetchall()]
    cursor.close()
    connection.close()
    return ["All Dates"] + rows


def fetch_bills(date_filter, sort_option):
    query = "SELECT bill_no FROM sales_data"
    params = []
    if date_filter and date_filter != "All Dates":
        query += " WHERE DATE(sale_date) = %s"
        params.append(date_filter)

    order_map = {
        "Newest First": "sale_date DESC",
        "Oldest First": "sale_date ASC",
        "Highest Amount": "net_pay DESC",
        "Lowest Amount": "net_pay ASC",
    }
    query += " ORDER BY " + order_map.get(sort_option, "sale_date DESC")

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def load_bill_text(bill_no, bill_text):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """SELECT customer_name, contact, bill_amount, discount_amount,
        tax_amount, net_pay, sale_date FROM sales_data WHERE bill_no = %s""",
        (bill_no,),
    )
    bill = cursor.fetchone()
    cursor.execute(
        """SELECT product_name, quantity, price, discount_percent,
        discount_amount, final_price FROM sales_items WHERE bill_no = %s""",
        (bill_no,),
    )
    items = cursor.fetchall()
    cursor.close()
    connection.close()

    bill_text.delete("1.0", END)
    if not bill:
        return

    sale_date = (
        bill[6].strftime("%d/%m/%Y") if hasattr(bill[6], "strftime") else str(bill[6])
    )
    lines = [
        "StockApp-Inventory".center(66),
        "Phone No. 7905112734, Lucknow, 226026".center(66),
        "=" * 66,
        f"Customer Name: {bill[0]}",
        f"Phone no: {bill[1]}",
        f"Bill no: {bill_no:<18} Date: {sale_date}",
        "=" * 66,
        f"{'Name':<18}{'Qty':<7}{'Price':<12}{'Discount':<14}{'Final Price':<12}",
        "=" * 66,
    ]
    for item in items:
        lines.append(
            f"{str(item[0])[:17]:<18}{item[1]:<7}{money(item[2]):<12}"
            f"{float(item[3]):.1f}%={money(item[4]):<9}{money(item[5]):<12}"
        )
    lines.extend(
        [
            "=" * 66,
            f"Bill Amount      {money(bill[2])}",
            f"Total Discount   {money(bill[3])}",
            f"Tax              {money(bill[4])}",
            f"Net Pay          {money(bill[5])}",
            "=" * 66,
        ]
    )
    bill_text.insert("1.0", "\n".join(lines))


def admin_sales_form(window):
    initialize_database()
    add_home_button(window)

    global admin_sales_frame
    try:
        admin_sales_frame.destroy()
    except Exception:
        pass

    admin_sales_frame = Frame(window, bg="white", border=5, relief="groove")
    admin_sales_frame.place(relx=0.25, rely=0.18, relwidth=0.75, relheight=0.82)

    HeadingLabel = Label(
        admin_sales_frame,
        text="Customer Bill and Sales Analysis",
        font=("Times New Roman", 20, "bold"),
        bg="#000033",
        fg="white",
    )
    HeadingLabel.pack(fill=X, ipady=10)

    backButton = Button(
        admin_sales_frame,
        text="<",
        font=("Times New Roman", 20, "bold"),
        bg="white",
        fg="#000033",
        border=0,
        command=admin_sales_frame.destroy,
    )
    backButton.place(x=15, y=62, width=40, height=35)

    top_frame = Frame(admin_sales_frame, bg="#DAD9E4", border=2, relief="groove")
    top_frame.place(relx=0.02, rely=0.13, relwidth=0.96, relheight=0.11)

    Label(
        top_frame,
        text="Invoice No.",
        font=("Times New Roman", 13, "bold"),
        bg="#DAD9E4",
    ).place(relx=0.18, rely=0.28)
    invoice_entry = Entry(top_frame, font=("Times New Roman", 13), bg="lightyellow")
    invoice_entry.place(relx=0.30, rely=0.25, relwidth=0.16, relheight=0.5)

    date_combo = ttk.Combobox(
        top_frame, state="readonly", font=("Times New Roman", 12), values=fetch_dates()
    )
    date_combo.set("All Dates")
    date_combo.place(relx=0.62, rely=0.18, relwidth=0.24, relheight=0.28)

    sort_combo = ttk.Combobox(
        top_frame,
        state="readonly",
        font=("Times New Roman", 12),
        values=("Newest First", "Oldest First", "Highest Amount", "Lowest Amount"),
    )
    sort_combo.set("Newest First")
    sort_combo.place(relx=0.62, rely=0.55, relwidth=0.24, relheight=0.28)

    body = Frame(admin_sales_frame, bg="white")
    body.place(relx=0.02, rely=0.26, relwidth=0.96, relheight=0.58)

    bill_list_frame = LabelFrame(
        body,
        text="Saved Bills",
        font=("Times New Roman", 14, "bold"),
        bg="white",
        fg="#000033",
    )
    bill_list_frame.place(relx=0, rely=0, relwidth=0.22, relheight=1)
    bill_list = Listbox(bill_list_frame, font=("Times New Roman", 13))
    bill_scroll = Scrollbar(bill_list_frame, orient=VERTICAL, command=bill_list.yview)
    bill_list.config(yscrollcommand=bill_scroll.set)
    bill_scroll.pack(side=RIGHT, fill=Y)
    bill_list.pack(fill=BOTH, expand=True, padx=5, pady=5)

    bill_area = LabelFrame(
        body,
        text="Customer Bill Area",
        font=("Times New Roman", 14, "bold"),
        bg="white",
        fg="#000033",
    )
    bill_area.place(relx=0.24, rely=0, relwidth=0.43, relheight=1)
    bill_text = Text(bill_area, font=("Courier New", 10), bg="lightyellow")
    bill_text.pack(fill=BOTH, expand=True, padx=6, pady=6)

    summary_frame = LabelFrame(
        body,
        text="Product Sales Summary",
        font=("Times New Roman", 14, "bold"),
        bg="white",
        fg="#000033",
    )
    summary_frame.place(relx=0.69, rely=0, relwidth=0.31, relheight=1)
    total_sales_var = StringVar(value="Total Sales Amount: 0.00")
    Label(
        summary_frame,
        textvariable=total_sales_var,
        font=("Times New Roman", 13, "bold"),
        bg="white",
        fg="#000033",
    ).pack(fill=X, pady=8)
    sales_tree = ttk.Treeview(
        summary_frame, columns=("product", "qty", "amount"), show="headings"
    )
    sales_tree.heading("product", text="Product Name")
    sales_tree.heading("qty", text="Qty Sold")
    sales_tree.heading("amount", text="Total Amount")
    sales_tree.column("product", width=150, anchor=CENTER)
    sales_tree.column("qty", width=75, anchor=CENTER)
    sales_tree.column("amount", width=105, anchor=CENTER)
    sales_tree.pack(fill=BOTH, expand=True, padx=5, pady=(0, 5))

    def load_summary():
        sales_tree.delete(*sales_tree.get_children())
        params = []
        where = ""
        if date_combo.get() != "All Dates":
            where = "WHERE DATE(sd.sale_date) = %s"
            params.append(date_combo.get())

        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            f"""SELECT si.product_name, SUM(si.quantity), SUM(si.final_price)
            FROM sales_items si
            JOIN sales_data sd ON sd.bill_no = si.bill_no
            {where}
            GROUP BY si.product_name
            ORDER BY SUM(si.final_price) DESC""",
            params,
        )
        rows = cursor.fetchall()
        cursor.execute(
            "SELECT COALESCE(SUM(net_pay), 0) FROM sales_data "
            + ("WHERE DATE(sale_date) = %s" if date_combo.get() != "All Dates" else ""),
            params,
        )
        total = cursor.fetchone()[0]
        cursor.close()
        connection.close()

        total_sales_var.set(f"Total Sales Amount: {money(total)}")
        for row in rows:
            sales_tree.insert("", END, values=(row[0], int(row[1]), money(row[2])))

    def show_selected_bill(event=None):
        selected = bill_list.curselection()
        if not selected:
            return
        bill_no = int(bill_list.get(selected[0]).replace(".txt", ""))
        load_bill_text(bill_no, bill_text)

    def load_bills():
        bill_list.delete(0, END)
        for row in fetch_bills(date_combo.get(), sort_combo.get()):
            bill_list.insert(END, f"{row[0]}.txt")
        if bill_list.size():
            bill_list.selection_set(0)
            show_selected_bill()
        else:
            bill_text.delete("1.0", END)
        load_summary()

    def search_bill():
        value = invoice_entry.get().strip()
        if not value:
            messagebox.showerror("Error", "Please enter invoice number")
            return

        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """SELECT bill_no FROM sales_data
            WHERE bill_no = %s OR customer_name LIKE %s OR contact LIKE %s
            ORDER BY bill_no DESC""",
            (value if value.isdigit() else 0, f"%{value}%", f"%{value}%"),
        )
        rows = cursor.fetchall()
        cursor.close()
        connection.close()

        bill_list.delete(0, END)
        for row in rows:
            bill_list.insert(END, f"{row[0]}.txt")
        if rows:
            bill_list.selection_set(0)
            show_selected_bill()
        else:
            bill_text.delete("1.0", END)
            messagebox.showinfo("Not Found", "No bill matched your search")

    def export_report():
        filename = os.path.join(APP_DIR, "admin_sales_report.csv")
        rows = [sales_tree.item(item)["values"] for item in sales_tree.get_children()]
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Product Name", "Quantity Sold", "Total Sales Amount"])
            writer.writerows(rows)
        messagebox.showinfo("Exported", f"Report exported to {filename}")

    def reset_filters():
        invoice_entry.delete(0, END)
        date_combo.config(values=fetch_dates())
        date_combo.set("All Dates")
        sort_combo.set("Newest First")
        load_bills()

    Button(
        top_frame,
        text="Search Bill",
        command=search_bill,
        font=("Times New Roman", 12, "bold"),
        bg="#000033",
        fg="white",
        border=3,
        relief="groove",
    ).place(relx=0.48, rely=0.18, relwidth=0.10, relheight=0.64)
    Button(
        admin_sales_frame,
        text="Export",
        command=export_report,
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        border=3,
        relief="groove",
    ).place(relx=0.38, rely=0.88, relwidth=0.11, relheight=0.06)
    Button(
        admin_sales_frame,
        text="Show Report",
        command=load_bills,
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        border=3,
        relief="groove",
    ).place(relx=0.52, rely=0.88, relwidth=0.13, relheight=0.06)
    Button(
        admin_sales_frame,
        text="Reset",
        command=reset_filters,
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        border=3,
        relief="groove",
    ).place(relx=0.68, rely=0.88, relwidth=0.11, relheight=0.06)

    bill_list.bind("<<ListboxSelect>>", show_selected_bill)
    date_combo.bind("<<ComboboxSelected>>", lambda event: load_bills())
    sort_combo.bind("<<ComboboxSelected>>", lambda event: load_bills())
    load_bills()


if __name__ == "__main__":
    root = Tk()
    root.title("Inventory Management System")
    root.state("zoomed")
    root.configure(bg="white")
    admin_sales_form(root)
    root.mainloop()
