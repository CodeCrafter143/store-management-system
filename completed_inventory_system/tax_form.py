from tkinter import *
from tkinter import messagebox
from db import initialize_database, get_connection
from homepage import add_home_button


def get_tax_percent():
    initialize_database()
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT tax_percent FROM tax_settings WHERE id = 1")
    row = cursor.fetchone()
    cursor.close()
    connection.close()
    return float(row[0]) if row else 10.0


def save_tax(value):
    try:
        tax_percent = float(value)
        if tax_percent < 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Please enter a valid tax percent")
        return

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """INSERT INTO tax_settings (id, tax_percent)
        VALUES (1, %s)
        ON DUPLICATE KEY UPDATE tax_percent = VALUES(tax_percent)""",
        (tax_percent,),
    )
    connection.commit()
    cursor.close()
    connection.close()
    messagebox.showinfo("Success", "Tax percent saved successfully")


def tax_form(window):
    add_home_button(window)
    global tax_frame
    try:
        tax_frame.destroy()
    except Exception:
        pass

    tax_frame = Frame(window, bg="white", border=5, relief="groove")
    tax_frame.place(relx=0.25, rely=0.18, relwidth=0.75, relheight=0.82)

    Label(
        tax_frame,
        text="Tax Settings",
        font=("Times New Roman", 20, "bold"),
        bg="#000033",
        fg="white",
    ).pack(fill=X, ipady=10)

    content = Frame(tax_frame, bg="#DAD9E4", border=3, relief="groove")
    content.place(relx=0.25, rely=0.22, relwidth=0.5, relheight=0.42)

    Label(
        content,
        text="Current Sales Tax (%)",
        font=("Times New Roman", 18, "bold"),
        bg="#DAD9E4",
        fg="#000033",
    ).pack(pady=(45, 10))

    tax_entry = Entry(
        content,
        font=("Times New Roman", 20, "bold"),
        bg="lightyellow",
        justify=CENTER,
        bd=3,
    )
    tax_entry.pack(ipady=8, padx=120, fill=X)
    tax_entry.insert(0, str(get_tax_percent()))

    Button(
        content,
        text="Save Tax",
        command=lambda: save_tax(tax_entry.get()),
        font=("Times New Roman", 15, "bold"),
        bg="#000033",
        fg="white",
        cursor="hand2",
        bd=4,
        relief="groove",
    ).pack(pady=30, ipadx=30, ipady=5)

    Button(
        tax_frame,
        text="Back",
        command=tax_frame.destroy,
        font=("Times New Roman", 13, "bold"),
        bg="#000033",
        fg="white",
        cursor="hand2",
    ).place(x=18, y=70, width=90, height=35)
