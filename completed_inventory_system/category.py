from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from employees import connect_database
from homepage import add_home_button


def select_data(event, id_entry, name_entry, description_text, treeview):
    index = treeview.selection()
    content = treeview.item(index)
    actual_content = content["values"]
    id_entry.delete(0, END)
    name_entry.delete(0, END)
    description_text.delete("1.0", END)
    id_entry.insert(0, actual_content[0])
    name_entry.insert(0, actual_content[1])
    description_text.insert(1.0, actual_content[2])


def treeview_data(treeview):
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute("use inventory_system")
        cursor.execute("SELECT * FROM category_data")
        records = cursor.fetchall()
        treeview.delete(*treeview.get_children())
        for record in records:
            treeview.insert("", END, values=record)
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {e}")
    finally:
        cursor.close()
        connection.close()


def add_category(id, name, description, treeview):
    if id == "" or name == "" or description == "":
        messagebox.showerror("Error", "All fields are required")
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        try:
            cursor.execute("use inventory_system")
            cursor.execute("SELECT * FROM category_data WHERE id = %s", (id,))
            if cursor.fetchone():
                messagebox.showerror("Error", "Category ID already exists")
                return
            cursor.execute(
                "CREATE TABLE IF NOT EXISTS category_data (id VARCHAR(10) PRIMARY KEY, name VARCHAR(100), description TEXT)"
            )

            cursor.execute(
                "INSERT INTO category_data VALUES (%s, %s, %s)",
                (id, name, description),
            )
            connection.commit()
            messagebox.showinfo("Success", "Category added successfully")
            treeview_data(treeview)
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")
        finally:
            cursor.close()
            connection.close()


def delete_category():
    selected = treeview.selection()
    if not selected:
        messagebox.showerror("Error", "No Category selected")
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute("USE inventory_system")
        # this is for number only and letter only
        # * id = treeview.item(selected)["values"][0]
        id = str(treeview.item(selected[0])["values"][0])
        cursor.execute("DELETE FROM category_data WHERE id = %s", (id,))
        connection.commit()
        treeview_data(treeview)
        messagebox.showinfo("Success", "Category deleted successfully")


def category_form(window):
    add_home_button(window)

    global employees, back_image, supplier, logo_category, category_frame, treeview
    # destroy old page if already exists
    try:
        category_frame.destroy()
    except:
        pass
    category_frame = Frame(window, bg="white", border=5, relief="groove")
    category_frame.place(relx=0.25, rely=0.18, relwidth=0.75, relheight=0.82)

    HeadingLabel = Label(
        category_frame,
        text="Category Details",
        font=("Times New Roman", 20, "bold"),
        bg="#000033",
        fg="white",
    )
    HeadingLabel.pack(fill=X, ipady=10)

    # back button
    back_image = PhotoImage(file="back_button.png")
    back_image = back_image.subsample(5, 5)
    backButton = Button(
        category_frame,
        image=back_image,
        bg="white",
        border=0,
        command=lambda: category_frame.destroy(),
    )
    backButton.place(x=15, y=65, relwidth=0.03, relheight=0.03)

    # *left frame
    leftFrame = Frame(category_frame, bg="#FFFFFF")
    leftFrame.place(x=30, y=100, relwidth=0.45, relheight=0.85)

    # picture profile

    logo_category = PhotoImage(file="logo_category.png")
    imageLabel = Label(leftFrame, image=logo_category)
    imageLabel.pack()

    # *right frame
    right_frame = Frame(category_frame, bg="#FFFFFF", border=5, relief="groove")
    right_frame.place(relx=0.5, y=100, relwidth=0.48, relheight=0.85)

    id_label = Label(
        right_frame,
        text="Category ID",
        font=("Times New Roman", 12, "bold"),
        bg="white",
    )
    id_label.grid(row=0, column=0, padx=20, pady=20, sticky="w")
    id_entry = Entry(
        right_frame,
        font=("Times New Roman", 12),
        bg="lightyellow",
        width=30,
        border=2,
        relief="groove",
    )
    id_entry.grid(row=0, column=1, padx=25, pady=20, ipady=2)

    # *supplier name
    name_label = Label(
        right_frame,
        text="Category Name",
        font=("Times New Roman", 12, "bold"),
        bg="white",
    )
    name_label.grid(row=1, column=0, padx=20, pady=20, sticky="w")

    name_entry = Entry(
        right_frame,
        font=("Times New Roman", 12),
        bg="white",
        width=30,
        border=2,
        relief="groove",
    )
    name_entry.grid(row=1, column=1, padx=25, pady=20, ipady=2)

    description_label = Label(
        right_frame,
        text="Description",
        font=("Times New Roman", 12, "bold"),
        bg="white",
    )
    description_label.grid(row=3, column=0, padx=20, pady=5)
    description_text = Text(
        right_frame,
        font=("Times New Roman", 12),
        bg="lightyellow",
        height=6,
        width=30,
        border=2,
        relief="groove",
    )
    description_text.grid(
        row=3,
        column=1,
        padx=25,
        pady=5,
        sticky="w",
    )

    # *button frame
    button_frame = Frame(
        right_frame,
        bg="#FFFFFF",
    )
    button_frame.grid(row=4, columnspan=2, padx=(25, 0), pady=(20, 0))

    # button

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
        command=lambda: add_category(
            id_entry.get(),
            name_entry.get(),
            description_text.get("1.0", END).strip(),
            treeview,
        ),
    )
    add_button.grid(row=0, column=0, padx=10)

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
        command=lambda: delete_category(),
    )
    delete_button.grid(row=0, column=2, padx=20)

    treeview_frame = Frame(right_frame, bg="#429C67", border=2, relief="groove")
    treeview_frame.place(
        relx=0,
        rely=0.5,
        relwidth=1,
        relheight=0.5,
    )

    # *scroll Y,X
    scrolly = Scrollbar(treeview_frame, orient=VERTICAL)
    scrollx = Scrollbar(treeview_frame, orient=HORIZONTAL)

    # *treeview
    treeview = ttk.Treeview(
        treeview_frame,
        columns=("id", "name", "description"),
        show="headings",
        height=10,
        yscrollcommand=scrolly.set,
        xscrollcommand=scrollx.set,
    )

    scrolly.pack(side=RIGHT, fill=Y)
    scrollx.pack(side=BOTTOM, fill=X)
    scrollx.config(command=treeview.xview)
    scrolly.config(command=treeview.yview)

    treeview.pack(fill=BOTH, expand=1, pady=10)

    treeview.heading("id", text="ID")
    treeview.heading("name", text="Category Name")
    treeview.heading("description", text="Description")

    # *column
    treeview.column("id", width=50, anchor=CENTER, stretch=True)
    treeview.column("name", width=200, anchor=CENTER, stretch=True)
    treeview.column("description", width=400, anchor=CENTER, stretch=True)

    treeview_data(treeview)

    treeview.bind(
        "<ButtonRelease-1>",
        lambda event: select_data(
            event,
            id_entry,
            name_entry,
            description_text,
            treeview,
        ),
    )
