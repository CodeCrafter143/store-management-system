from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from employees import connect_database
from homepage import add_home_button

#! All function here


def reorder_ids(cursor, connection):
    cursor.execute("SET @count = 0")
    cursor.execute("UPDATE product_data SET id = (@count := @count + 1) ORDER BY id")
    cursor.execute("ALTER TABLE product_data AUTO_INCREMENT = 1")
    connection.commit()


def get_next_id(cursor, product_data):
    cursor.execute(f"""
        SELECT MIN(t1.id + 1) 
        FROM {product_data} t1
        WHERE NOT EXISTS (
            SELECT 1 FROM {product_data} t2 WHERE t2.id = t1.id + 1
        )
    """)
    result = cursor.fetchone()[0]
    return result if result else 1


# * select data from treeview
def select_data(
    event,
    category_combobox,
    supplier_combobox,
    nameEntry,
    priceEntry,
    quantityEntry,
    status_combobox,
    treeview,
):
    index = treeview.selection()
    if not index:
        return
    selected_item = treeview.item(index)
    data = selected_item["values"]
    category_combobox.set(data[1])
    supplier_combobox.set(data[2])
    nameEntry.delete(0, END)
    nameEntry.insert(0, data[3])
    priceEntry.delete(0, END)
    priceEntry.insert(0, data[4])
    quantityEntry.delete(0, END)
    quantityEntry.insert(0, data[5])
    status_combobox.set(data[6])


# *Treeview data
def treeview_data(treeview):
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute("USE inventory_system")
        cursor.execute("SELECT * FROM product_data")
        records = cursor.fetchall()
        treeview.delete(*treeview.get_children())
        for record in records:
            treeview.insert("", END, values=record)
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")
    finally:
        cursor.close()
        connection.close()


# * fetch_supplier_category
def fetch_supplier_category(category_combobox, supplier_combobox):
    supplier_options = []
    category_options = []
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    cursor.execute("USE inventory_system")
    cursor.execute("SELECT name FROM category_data")
    names = cursor.fetchall()
    if len(names) == 0:
        category_combobox.set("No Category")
    for name in names:
        category_options.append(name[0])
    category_combobox.config(values=category_options)

    # supplier options
    cursor.execute("SELECT name FROM supplier_data")
    names = cursor.fetchall()
    if len(names) == 0:
        supplier_combobox.set("No Supplier")
    for name in names:
        supplier_options.append(name[0])
    supplier_combobox.config(values=supplier_options)


# * Add Button
def add_product(category, supplier, name, price, quantity, status, treeview):
    if category == "Empty" or category == "No Category":
        messagebox.showerror("Error", "Please add a category first")
    elif supplier == "Empty" or supplier == "No Supplier":
        messagebox.showerror("Error", "Please add a supplier first")
    elif (
        category == "Select"
        or supplier == "Select"
        or name == ""
        or price == ""
        or quantity == ""
        or status == "Select"
    ):
        messagebox.showerror("Error", "All fields are required")
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute("USE inventory_system")
        cursor.execute(
            "CREATE TABLE IF NOT EXISTS product_data (id INT PRIMARY KEY, category VARCHAR(100), supplier VARCHAR(100), name VARCHAR(100), price DECIMAL(10, 2), quantity INT, status VARCHAR(50))"
        )
        #                                                              👆 removed AUTO_INCREMENT

        cursor.execute("SELECT * FROM product_data WHERE name = %s", (name,))
        if cursor.fetchone():
            messagebox.showerror("Error", "Product with this name already exists")
            return

        next_id = get_next_id(cursor, "product_data")  # 👈 get the gap-filling ID

        cursor.execute(
            "INSERT INTO product_data (id, category, supplier, name, price, quantity, status) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (next_id, category, supplier, name, price, quantity, status),
        )
        #                                          👆 added id                                                                                     👆 added next_id
        connection.commit()
        messagebox.showinfo("Success", "Product added successfully")
        treeview_data(treeview)


def update_product(category, supplier, name, price, quantity, status, treeview):
    index = treeview.selection()
    if not index:
        return
    dict = treeview.item(index)
    content = dict["values"]
    id = content[0]
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    cursor.execute("USE inventory_system")
    cursor.execute("SELECT * from product_data WHERE id = %s", (id,))
    current_data = cursor.fetchone()
    current_data = current_data[1:]
    current_data = list(current_data)
    current_data[3] = str(current_data[3])
    current_data = tuple(current_data)
    quantity = int(quantity)
    new_data = (category, supplier, name, price, quantity, status)
    if current_data == new_data:
        messagebox.showinfo("Info", "No change detected!!!!")
        return

    cursor.execute(
        "UPDATE product_data SET category=%s, supplier=%s, name=%s, price=%s, quantity=%s, status=%s WHERE id= %s",
        (category, supplier, name, price, quantity, status, id),
    )
    connection.commit()
    messagebox.showinfo("info", "Data is Updated")
    treeview_data(treeview)


def delete_product(treeview):
    index = treeview.selection()
    if not index:
        messagebox.showerror("Error", "Please select a product to delete")
        return
    dict = treeview.item(index)
    content = dict["values"]
    id = content[0]
    ans = messagebox.askyesno("Confirm", "Do you really want to delete this product?")
    if ans:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        try:
            cursor.execute("USE inventory_system")
            cursor.execute("DELETE FROM product_data WHERE id = %s", id)
            connection.commit()
            reorder_ids(cursor, connection)
            treeview_data(treeview)
            messagebox.showinfo("Info", "Product is deleted")
        except Exception as e:
            messagebox.showerror("Error", f"Error occurred: {str(e)}")
        finally:
            cursor.close()
            connection.close()


def clear_fields(
    category_combobox,
    supplier_combobox,
    name_entry,
    price_entry,
    quantity_entry,
    status_combobox,
):

    category_combobox.set("Select")
    supplier_combobox.set("Select")
    name_entry.delete(0, END)
    price_entry.delete(0, END)
    quantity_entry.delete(0, END)
    status_combobox.set("Select")


def search_product(search_combobox, searchEntry):
    if search_combobox.get() in ("Search By", "Select By"):
        messagebox.showerror("Error", "Please select a search type")
    elif searchEntry.get() == "":
        messagebox.showerror("Error", "Please enter a search term")
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute("USE inventory_system")
        search_type = search_combobox.get().lower()
        search_term = searchEntry.get()
        query = f"SELECT * FROM product_data WHERE {search_type} LIKE %s"
        cursor.execute(query, ("%" + search_term + "%",))
        records = cursor.fetchall()
        treeview.delete(*treeview.get_children())
        for record in records:
            treeview.insert("", END, values=record)


def show_all_products(treeview):
    treeview_data(treeview)


def product_form(window):
    add_home_button(window)
    global back_image, employees, supplier_frame, treeview
    # destroy old page if already exists
    try:
        product_frame.destroy()
    except:
        pass
    product_frame = Frame(window, bg="white", border=5, relief="groove")
    product_frame.place(relx=0.25, rely=0.18, relwidth=0.75, relheight=0.82)

    HeadingLabel = Label(
        product_frame,
        text="Product Details",
        font=("Times New Roman", 20, "bold"),
        bg="#000033",
        fg="white",
    )
    HeadingLabel.pack(fill=X, ipady=10)

    # back button
    back_image = PhotoImage(file="back_button.png")
    back_image = back_image.subsample(5, 5)
    backButton = Button(
        product_frame,
        image=back_image,
        bg="white",
        border=0,
        command=product_frame.destroy,
    )
    backButton.place(x=15, y=65)

    # *left frame
    leftFrame = Frame(product_frame, bg="#DAD9E4", border=3, relief="groove")
    leftFrame.place(x=10, y=100, relwidth=0.4, relheight=0.85)

    # * category_label
    product_head = Label(
        leftFrame,
        text="~~~ Product Details ~~~",
        font=("Times New Roman", 15, "bold"),
        bg="#061253",
        fg="#FFFFFF",
        bd=5,
        relief="groove",
    )
    product_head.place(relx=0, rely=0, relwidth=0.9999, relheight=0.1)

    # * category_label
    categoryLabel = Label(
        leftFrame,
        text="Category",
        font=("Times New Roman", 16, "bold"),
        bg="#DAD9E4",
        fg="#000000",
    )
    categoryLabel.place(relx=0, rely=0.2, relwidth=0.25, relheight=0.05)
    # category dropdown
    category_combobox = ttk.Combobox(
        leftFrame, state="readonly", font=("Times New Roman", 12)
    )
    category_combobox.place(relx=0.3, rely=0.2, relwidth=0.65, relheight=0.05)
    category_combobox.set("Select")

    # * supplier_label
    supplierLabel = Label(
        leftFrame,
        text="Supplier",
        font=("Times New Roman", 16, "bold"),
        bg="#DAD9E4",
        fg="#000000",
    )
    supplierLabel.place(relx=0, rely=0.3, relwidth=0.25, relheight=0.05)
    # supplier dropdown
    supplier_combobox = ttk.Combobox(
        leftFrame,
        state="readonly",
        font=("Times New Roman", 12),
    )
    supplier_combobox.place(relx=0.3, rely=0.3, relwidth=0.65, relheight=0.05)
    supplier_combobox.set("Select")

    # * name_label
    nameLabel = Label(
        leftFrame,
        text="Name",
        font=("Times New Roman", 16, "bold"),
        bg="#DAD9E4",
        fg="#000000",
    )
    nameLabel.place(relx=0, rely=0.4, relwidth=0.25, relheight=0.05)
    # name entry
    nameEntry = Entry(leftFrame, font=("Times New Roman", 12), bg="lightyellow")
    nameEntry.place(relx=0.3, rely=0.4, relwidth=0.65, relheight=0.05)

    # *price label
    priceLabel = Label(
        leftFrame,
        text="Price",
        font=("Times New Roman", 16, "bold"),
        bg="#DAD9E4",
        fg="#000000",
    )
    priceLabel.place(relx=0, rely=0.5, relwidth=0.25, relheight=0.05)
    # price entry
    priceEntry = Entry(leftFrame, font=("Times New Roman", 12), bg="lightyellow")
    priceEntry.place(relx=0.3, rely=0.5, relwidth=0.65, relheight=0.05)

    # *quantity label
    quantityLabel = Label(
        leftFrame,
        text="Quantity",
        font=("Times New Roman", 16, "bold"),
        bg="#DAD9E4",
        fg="#000000",
    )
    quantityLabel.place(relx=0, rely=0.6, relwidth=0.25, relheight=0.05)
    # *quantity entry
    quantityEntry = Entry(leftFrame, font=("Times New Roman", 12), bg="lightyellow")
    quantityEntry.place(relx=0.3, rely=0.6, relwidth=0.65, relheight=0.05)

    # *status label
    statusLabel = Label(
        leftFrame,
        text="Status",
        font=("Times New Roman", 16, "bold"),
        bg="#DAD9E4",
        fg="#000000",
    )
    statusLabel.place(relx=0, rely=0.7, relwidth=0.25, relheight=0.05)
    # *status dropdown
    status_combobox = ttk.Combobox(
        leftFrame,
        state="readonly",
        font=("Times New Roman", 12),
        values=["Active", "Inactive"],
    )
    status_combobox.place(relx=0.3, rely=0.7, relwidth=0.65, relheight=0.05)
    status_combobox.set("Select")

    button_frame = Frame(leftFrame, bg="#DAD9E4", border=2, relief="groove")
    button_frame.place(relx=0, rely=0.8, relwidth=1, relheight=0.2)

    # *save button
    add_button = Button(
        button_frame,
        text="Add",
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        width=7,
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: add_product(
            category_combobox.get(),
            supplier_combobox.get(),
            nameEntry.get(),
            priceEntry.get(),
            quantityEntry.get(),
            status_combobox.get(),
            treeview,
        ),
    )
    add_button.place(relx=0.07, rely=0.34, relwidth=0.16, relheight=0.3)

    # *update button
    update_button = Button(
        button_frame,
        text="Update",
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        width=7,
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: update_product(
            category_combobox.get(),
            supplier_combobox.get(),
            nameEntry.get(),
            priceEntry.get(),
            quantityEntry.get(),
            status_combobox.get(),
            treeview,
        ),
    )
    update_button.place(relx=0.30, rely=0.34, relwidth=0.16, relheight=0.3)

    # *delete button
    delete_button = Button(
        button_frame,
        text="Delete",
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        width=7,
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: delete_product(treeview),
    )
    delete_button.place(relx=0.55, rely=0.34, relwidth=0.16, relheight=0.3)

    # *clear button
    clear_button = Button(
        button_frame,
        text="Clear",
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        width=7,
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: clear_fields(
            category_combobox,
            supplier_combobox,
            nameEntry,
            priceEntry,
            quantityEntry,
            status_combobox,
        ),
    )
    clear_button.place(relx=0.78, rely=0.34, relwidth=0.16, relheight=0.3)

    # search frame
    search_frame = LabelFrame(
        product_frame,
        text="Search Product",
        font=("Times New Roman", 16, "bold"),
        bg="#DAD9E4",
        border=2,
        relief="groove",
    )
    search_frame.place(relx=0.416, y=100, relwidth=0.58, relheight=0.085)

    # searh combobox
    search_combobox = ttk.Combobox(
        search_frame,
        state="readonly",
        font=("Times New Roman", 12),
        values=["ID", "Category", "Supplier", "Name", "Status"],
    )
    search_combobox.place(relx=0.01, rely=0.2, relwidth=0.25, relheight=0.6)
    search_combobox.set("Select By")

    # search entry
    searchEntry = Entry(search_frame, font=("Times New Roman", 12), bg="lightyellow")
    searchEntry.place(relx=0.27, rely=0.2, relwidth=0.3, relheight=0.6)

    # search button
    search_button = Button(
        search_frame,
        text="Search",
        font=("Times New Roman", 12, "bold"),
        bg="#000033",
        fg="white",
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: search_product(search_combobox, searchEntry),
    )
    search_button.place(relx=0.6, rely=0.08, relwidth=0.15, relheight=0.8)

    # show all button
    show_all_button = Button(
        search_frame,
        text="Show All",
        font=("Times New Roman", 12, "bold"),
        bg="#000033",
        fg="white",
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: show_all_products(treeview),
    )
    show_all_button.place(relx=0.77, rely=0.08, relwidth=0.15, relheight=0.8)

    # right frame
    rightFrame = Frame(product_frame, bg="#BDE6DC", border=3, relief="groove")
    rightFrame.place(relx=0.416, y=170, relwidth=0.58, relheight=0.76)

    # *scroll Y,X
    scrolly = Scrollbar(rightFrame, orient=VERTICAL)
    scrollx = Scrollbar(rightFrame, orient=HORIZONTAL)

    # *treeview
    treeview = ttk.Treeview(
        rightFrame,
        columns=("id", "category", "supplier", "name", "price", "quantity", "status"),
        show="headings",
        height=30,
        yscrollcommand=scrolly.set,
        xscrollcommand=scrollx.set,
    )
    scrolly.pack(side=RIGHT, fill=Y)
    scrollx.pack(side=BOTTOM, fill=X)
    scrollx.config(command=treeview.xview)
    scrolly.config(command=treeview.yview)

    treeview.pack(fill=BOTH, expand=1, pady=10)

    treeview.heading("id", text="ID")
    treeview.heading("category", text="Category")
    treeview.heading("supplier", text="Supplier")
    treeview.heading("name", text="Name")
    treeview.heading("price", text="Price")
    treeview.heading("quantity", text="Quantity")
    treeview.heading("status", text="Status")

    # *column
    treeview.column("id", width=50, anchor=CENTER, stretch=True)
    treeview.column("category", width=150, anchor=CENTER, stretch=True)
    treeview.column("supplier", width=150, anchor=CENTER, stretch=True)
    treeview.column("name", width=200, anchor=CENTER, stretch=True)
    treeview.column("price", width=100, anchor=CENTER, stretch=True)
    treeview.column("quantity", width=100, anchor=CENTER, stretch=True)
    treeview.column("status", width=100, anchor=CENTER, stretch=True)

    fetch_supplier_category(category_combobox, supplier_combobox)
    treeview_data(treeview)

    treeview.bind(
        "<ButtonRelease-1>",
        lambda event: select_data(
            event,
            category_combobox,
            supplier_combobox,
            nameEntry,
            priceEntry,
            quantityEntry,
            status_combobox,
            treeview,
        ),
    )
