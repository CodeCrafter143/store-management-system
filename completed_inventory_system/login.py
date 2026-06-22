import os
import subprocess
import sys
from tkinter import *
from tkinter import messagebox

from db import initialize_database, get_connection

APP_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(APP_DIR)


def open_page(page, user_name):
    env = os.environ.copy()
    env["IMS_USER_NAME"] = user_name
    subprocess.Popen([sys.executable, os.path.join(APP_DIR, page)], env=env)
    window.destroy()


def login():
    username = username_entry.get().strip()
    password = password_entry.get().strip()
    if not username or not password:
        messagebox.showerror("Error", "Please enter username and password")
        return

    try:
        initialize_database()
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """SELECT name, user_type FROM employees_data
            WHERE (email = %s OR name = %s OR empid = %s) AND password = %s""",
            (username, username, username if username.isdigit() else 0, password),
        )
        user = cursor.fetchone()
        cursor.close()
        connection.close()
    except Exception as exc:
        messagebox.showerror("Database Error", f"Unable to login: {exc}")
        return

    if not user:
        messagebox.showerror("Error", "Invalid username or password")
        return

    name, user_type = user
    if str(user_type).lower() == "admin":
        open_page("dashboard.py", name)
    else:
        open_page("sales.py", name)


initialize_database()

window = Tk()
window.title("Inventory Management System - Login")
window.geometry("900x520+250+120")
window.configure(bg="#f4f6fb")
window.resizable(False, False)

left = Frame(window, bg="#000033")
left.place(relx=0, rely=0, relwidth=0.42, relheight=1)

logo = PhotoImage(file=os.path.join(APP_DIR, "inventory.png")).subsample(4, 4)
Label(left, image=logo, bg="#000033").pack(pady=(70, 20))
Label(
    left,
    text="Inventory\nManagement\nSystem",
    font=("Times New Roman", 30, "bold"),
    bg="#000033",
    fg="white",
    justify=CENTER,
).pack()

form = Frame(window, bg="#f4f6fb")
form.place(relx=0.42, rely=0, relwidth=0.58, relheight=1)

Label(
    form,
    text="Login",
    font=("Times New Roman", 34, "bold"),
    bg="#f4f6fb",
    fg="#000033",
).pack(pady=(75, 15))
Label(
    form,
    text="Use employee email, name, or ID",
    font=("Times New Roman", 13),
    bg="#f4f6fb",
    fg="#4a5568",
).pack(pady=(0, 30))

Label(form, text="Username", font=("Times New Roman", 15, "bold"), bg="#f4f6fb").pack(
    anchor="w", padx=95
)
username_entry = Entry(form, font=("Times New Roman", 15), bg="lightyellow", bd=2)
username_entry.pack(ipady=8, padx=95, fill=X, pady=(5, 20))

Label(form, text="Password", font=("Times New Roman", 15, "bold"), bg="#f4f6fb").pack(
    anchor="w", padx=95
)
password_entry = Entry(
    form, font=("Times New Roman", 15), bg="lightyellow", bd=2, show="*"
)
password_entry.pack(ipady=8, padx=95, fill=X, pady=(5, 28))
password_entry.bind("<Return>", lambda event: login())

Button(
    form,
    text="Login",
    command=login,
    font=("Times New Roman", 17, "bold"),
    bg="#000033",
    fg="white",
    activebackground="#15225f",
    activeforeground="white",
    cursor="hand2",
    bd=4,
    relief="groove",
).pack(ipady=7, padx=95, fill=X)

Label(
    form,
    text="Default admin: admin@example.com / admin123\nDefault employee: jane@example.com / emp123",
    font=("Times New Roman", 11),
    bg="#f4f6fb",
    fg="#596070",
    justify=CENTER,
).pack(pady=22)

window.mainloop()
