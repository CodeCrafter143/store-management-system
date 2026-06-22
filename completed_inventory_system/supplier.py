from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from employees import connect_database
from homepage import add_home_button


def select_data(
    event, invoice_entry, supplier_entry, contact_entry, description_text, treeview
):
    index = treeview.selection()
    content = treeview.item(index)
    actual_content = content["values"]
    invoice_entry.delete(0, END)
    supplier_entry.delete(0, END)
    contact_entry.delete(0, END)
    description_text.delete("1.0", END)
    invoice_entry.insert(0, actual_content[0])
    supplier_entry.insert(0, actual_content[1])
    contact_entry.insert(0, actual_content[2])
    description_text.insert(1.0, actual_content[3])


def treeview_data(treeview):
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute("use inventory_system")
        cursor.execute("SELECT * FROM supplier_data")
        records = cursor.fetchall()
        treeview.delete(*treeview.get_children())
        for record in records:
            treeview.insert("", END, values=record)
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")
    finally:
        cursor.close()
        connection.close()


def add_supplier(invoice, name, contact, description, treeview):
    if invoice == "" or name == "" or contact == "" or description == "":
        messagebox.showerror("Error", "All fields are required")
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        try:
            cursor.execute("use inventory_system")
            cursor.execute("SELECT * FROM supplier_data WHERE invoice = %s", (invoice,))
            if cursor.fetchone():
                messagebox.showerror("Error", "Invoice number already exists")
                return
            cursor.execute(
                "CREATE TABLE IF NOT EXISTS supplier_data (invoice INT PRIMARY KEY, name VARCHAR(100), contact VARCHAR(20), description TEXT)"
            )

            cursor.execute(
                "INSERT INTO supplier_data VALUES (%s, %s, %s, %s)",
                (invoice, name, contact, description),
            )
            connection.commit()
            messagebox.showinfo("Success", "Supplier added successfully")
            treeview_data(treeview)
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")
        finally:
            cursor.close()
            connection.close()


def update_supplier(invoice, name, contact, description, treeview):
    index = treeview.selection()
    if not index:
        return
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    cursor.execute("USE inventory_system")
    cursor.execute("SELECT * from supplier_data WHERE invoice = %s", (invoice,))
    current_data = cursor.fetchone()
    current_data = current_data[1:]
    new_data = (name, contact, description)

    if current_data == new_data:
        messagebox.showinfo("Info", "No change detected!!!!")
        return

    cursor.execute(
        "UPDATE supplier_data SET name=%s,contact=%s, description=%s WHERE invoice= %s",
        (name, contact, description, invoice),
    )
    connection.commit()
    messagebox.showinfo("info", "Data is Updated")
    treeview_data(treeview)


def delete_supplier():
    selected = treeview.selection()
    if not selected:
        messagebox.showerror("Error", "No Supplier selected")
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute("USE inventory_system")
        invoice = treeview.item(selected)["values"][0]
        cursor.execute("DELETE FROM supplier_data WHERE invoice = %s", (invoice,))
        connection.commit()
        treeview_data(treeview)
        messagebox.showinfo("Success", "Supplier deleted successfully")


def clear_fields(
    invoice_entry,
    supplier_entry,
    contact_entry,
    description_text,
    check,
):

    invoice_entry.delete(0, END)
    supplier_entry.delete(0, END)
    contact_entry.delete(0, END)
    description_text.delete("1.0", END)
    if check:
        treeview.selection_remove(treeview.selection())


def search_supplier(search_value, treeview):

    if search_value == "":
        messagebox.showerror("error", "Please enter invoice No.")
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute("use inventory_system")
        cursor.execute("SELECT * FROM supplier_data WHERE invoice=%s", search_value)
        record = cursor.fetchone()
        treeview.delete(*treeview.get_children())
        treeview.insert("", END, values=record)


def show_all():
    treeview_data(treeview)


def supplier_form(window):
    add_home_button(window)
    global back_image, employees, supplier_frame, treeview
    # destroy old page if already exists
    try:
        supplier_frame.destroy()
    except:
        pass

    supplier_frame = Frame(window, bg="white", border=5, relief="groove")
    supplier_frame.place(relx=0.25, rely=0.18, relwidth=0.75, relheight=0.82)

    # *heading label
    HeadingLabel = Label(
        supplier_frame,
        text="Supplier details",
        font=("Times New Roman", 20, "bold"),
        bg="#000033",
        fg="white",
    )
    HeadingLabel.pack(fill=X, ipady=10)

    # *Back button
    back_image = PhotoImage(file="back_button.png")
    back_image = back_image.subsample(5, 5)
    back_button = Button(
        supplier_frame,
        image=back_image,
        bg="white",
        border=0,
        relief="groove",
        cursor="hand2",
        command=lambda: supplier_frame.destroy(),
    )
    back_button.place(x=15, y=65)

    # *left frame
    leftFrame = Frame(supplier_frame, bg="#DAD9E4", border=2, relief="groove")
    leftFrame.place(x=10, y=100, relwidth=0.53, relheight=0.85)

    # *invoice number
    invoice_label = Label(
        leftFrame,
        text="Invoice No.",
        font=("Times New Roman", 12, "bold"),
        bg="#DAD9E4",
    )
    invoice_label.grid(row=0, column=0, padx=20, pady=20, sticky="w")
    invoice_entry = Entry(
        leftFrame,
        font=("Times New Roman", 12),
        bg="lightyellow",
        width=30,
        border=2,
        relief="groove",
    )
    invoice_entry.grid(row=0, column=1, padx=25, pady=20, ipady=2)

    # *supplier name
    supplier_label = Label(
        leftFrame,
        text="Supplier Name",
        font=("Times New Roman", 12, "bold"),
        bg="#DAD9E4",
    )
    supplier_label.grid(row=1, column=0, padx=20, pady=20, sticky="w")

    supplier_entry = Entry(
        leftFrame,
        font=("Times New Roman", 12),
        bg="white",
        width=30,
        border=2,
        relief="groove",
    )
    supplier_entry.grid(row=1, column=1, padx=25, pady=20, ipady=2)

    # *supplier contact
    contact_label = Label(
        leftFrame, text="Contact", font=("Times New Roman", 12, "bold"), bg="#DAD9E4"
    )
    contact_label.grid(row=2, column=0, padx=20, pady=20, sticky="w")
    contact_entry = Entry(
        leftFrame,
        font=("Times New Roman", 12),
        bg="lightyellow",
        width=30,
        border=2,
        relief="groove",
    )
    contact_entry.grid(row=2, column=1, padx=25, pady=20, ipady=2)

    # *supplier description
    description_label = Label(
        leftFrame,
        text="Description",
        font=("Times New Roman", 12, "bold"),
        bg="#DAD9E4",
    )
    description_label.grid(row=3, column=0, padx=20, pady=5, sticky="nw")
    description_text = Text(
        leftFrame,
        font=("Times New Roman", 12),
        bg="lightyellow",
        height=6,
        width=30,
        border=2,
        relief="groove",
    )
    description_text.grid(row=3, column=1, ipady=40)

    # *button frame
    button_frame = Frame(
        leftFrame,
        bg="#DAD9E4",
    )
    button_frame.grid(row=4, columnspan=2, padx=(30, 0), pady=(20, 0))

    # *save button
    add_button = Button(
        button_frame,
        text="Add",
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        width=10,
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: add_supplier(
            invoice_entry.get(),
            supplier_entry.get(),
            contact_entry.get(),
            description_text.get("1.0", END).strip(),
            treeview,
        ),
    )
    add_button.grid(row=0, column=0, padx=20, pady=60)

    # *update button
    update_button = Button(
        button_frame,
        text="Update",
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        width=10,
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: update_supplier(
            invoice_entry.get(),
            supplier_entry.get(),
            contact_entry.get(),
            description_text.get("1.0", END).strip(),
            treeview,
        ),
    )
    update_button.grid(row=0, column=1, padx=20, pady=60)

    # *delete button
    delete_button = Button(
        button_frame,
        text="Delete",
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        width=10,
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: delete_supplier(),
    )
    delete_button.grid(row=0, column=2, padx=20, pady=60)

    # *clear button
    clear_button = Button(
        button_frame,
        text="Clear",
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        width=10,
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: clear_fields(
            invoice_entry, supplier_entry, contact_entry, description_text, True
        ),
    )
    clear_button.grid(row=0, column=3, padx=20, pady=60)

    # *right frame
    right_frame = Frame(supplier_frame, bg="#FFFFFF", border=4, relief="groove")
    right_frame.place(relx=0.545, y=100, relwidth=0.45, relheight=0.65)

    # * search_frame
    search_frame = Frame(right_frame, bg="#FFFFFF")
    search_frame.pack(fill="x", padx=10, pady=(10, 0))

    # Make grid columns responsive
    search_frame.grid_columnconfigure(1, weight=3)  # Entry gets more space
    search_frame.grid_columnconfigure(2, weight=1)
    search_frame.grid_columnconfigure(3, weight=1)

    num_label = Label(
        search_frame,
        text="Invoice No.",
        font=("Times New Roman", 12, "bold"),
        bg="#FFFFFF",
    )
    num_label.grid(row=0, column=0, padx=20, sticky="w")

    search_entry = Entry(
        search_frame,
        font=("Times New Roman", 12),
        bg="lightyellow",
        border=2,
        relief="groove",
    )
    search_entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))

    search_button = Button(
        search_frame,
        text="Search",
        font=("Times New Roman", 11, "bold"),
        bg="#000033",
        fg="white",
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: search_supplier(search_entry.get(), treeview),
    )
    search_button.grid(
        row=0,
        column=2,
        padx=(0, 10),
        sticky="ew",
    )

    show_button = Button(
        search_frame,
        text="Show All",
        font=("Times New Roman", 11, "bold"),
        bg="#000033",
        fg="white",
        border=2,
        relief="groove",
        cursor="hand2",
        command=lambda: show_all(),
    )
    show_button.grid(
        row=0,
        column=3,
        padx=(10, 10),
        sticky="ew",
    )

    # *scroll Y,X
    scrolly = Scrollbar(right_frame, orient=VERTICAL)
    scrollx = Scrollbar(right_frame, orient=HORIZONTAL)

    # *treeview
    treeview = ttk.Treeview(
        right_frame,
        columns=("invoice", "name", "contact", "description"),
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

    treeview.heading("invoice", text="Invoice No.")
    treeview.heading("name", text="Supplier Name")
    treeview.heading("contact", text="Contact")
    treeview.heading("description", text="Description")

    # *column
    treeview.column("invoice", width=50, anchor=CENTER, stretch=True)
    treeview.column("name", width=200, anchor=CENTER, stretch=True)
    treeview.column("contact", width=150, anchor=CENTER, stretch=True)
    treeview.column("description", width=300, anchor=CENTER, stretch=True)

    treeview_data(treeview)

    treeview.bind(
        "<ButtonRelease-1>",
        lambda event: select_data(
            event,
            invoice_entry,
            supplier_entry,
            contact_entry,
            description_text,
            treeview,
        ),
    )
