from datetime import date
from tkinter import *
from tkinter import ttk
from tkcalendar import DateEntry
import pymysql
from tkinter import messagebox
from homepage import add_home_button


def connect_database():
    try:
        connection = pymysql.connect(
            host="localhost",
            user="root",
            passwd="1234",
        )
        cursor = connection.cursor()
    except:
        messagebox.showerror("Error", "Database Connection Failed")
        return None, None
    return cursor, connection


def create_database_table():
    cursor, connection = connect_database()
    cursor.execute("CREATE DATABASE IF NOT EXISTS inventory_system")
    cursor.execute("USE inventory_system")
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


#! this fuction is used to display data in treeview
def treeview():
    cursor, connection = connect_database()
    if not cursor or not connection:
        return
    cursor.execute("USE inventory_system")
    try:
        cursor.execute("SELECT * FROM employees_data")
        employees_records = cursor.fetchall()
        employee_treeview.delete(*employee_treeview.get_children())
        for record in employees_records:
            employee_treeview.insert("", END, value=record)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to fetch data from database: {e}")
    finally:
        cursor.close()
        connection.close()


#! Button Add,Activated
def add_employee(
    empid,
    name,
    email,
    gender,
    dob,
    contact,
    emp_type,
    work_shift,
    education,
    address,
    doj,
    salary,
    user_type,
    password,
):
    if (
        empid == ""
        or name == ""
        or email == ""
        or gender == ""
        or contact == ""
        or emp_type == "Select type"
        or work_shift == "Select Shift"
        or education == "Select Education"
        or address == "\n"
        or salary == ""
        or user_type == "Select User Type"
        or password == ""
    ):
        messagebox.showerror(
            "keang hzz bro", "heryyyy pjol information sin jam add (Yab mg hah)"
        )
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute("USE inventory_system")
        try:
            cursor.execute("SELECT * FROM employees_data WHERE empid = %s", (empid,))
            if cursor.fetchone():
                messagebox.showerror(
                    "keang hzz bro",
                    "ID bos employee ng mean hz pjol ey tt (yab mg hah)?????????",
                )
                return
            address = address.strip()
            cursor.execute(
                "INSERT INTO employees_data VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    empid,
                    name,
                    email,
                    gender,
                    dob,
                    contact,
                    emp_type,
                    work_shift,
                    education,
                    address,
                    doj,
                    salary,
                    user_type,
                    password,
                ),
            )
            connection.commit()
            treeview()
            messagebox.showinfo("Success", "Employee added successfully")
        except Exception as e:
            messagebox.showerror("keang hzz bro", f"Failed to add employee: {e}")
        finally:
            connection.close()
            cursor.close()


#! Button Update fill information
# * when clicking on employee it automatically fills the fields with employee data, then we can update the data and click on update button to update the data in database and treeview
def select_data(
    event,
    empid_entry,
    name_entry,
    email_entry,
    gender_combo,
    dob_entry,
    contact_entry,
    emp_type_combo,
    work_shift_combo,
    edu_type_combo,
    address_text,
    doj_entry,
    salary_entry,
    user_type_combo,
    password_entry,
):
    index = employee_treeview.selection()
    content = employee_treeview.item(index)
    row = content["values"]
    clear_fields(
        empid_entry,
        name_entry,
        email_entry,
        gender_combo,
        dob_entry,
        contact_entry,
        emp_type_combo,
        work_shift_combo,
        edu_type_combo,
        address_text,
        doj_entry,
        salary_entry,
        user_type_combo,
        password_entry,
        False,
    )
    empid_entry.insert(0, row[0])
    name_entry.insert(0, row[1])
    email_entry.insert(0, row[2])
    gender_combo.set(row[3])
    dob_entry.set_date(row[4])
    contact_entry.insert(0, row[5])
    emp_type_combo.set(row[6])
    work_shift_combo.set(row[7])
    edu_type_combo.set(row[8])
    address_text.delete("1.0", END)
    address_text.insert("1.0", row[9])
    doj_entry.set_date(row[10])
    salary_entry.insert(0, row[11])
    user_type_combo.set(row[12])
    password_entry.insert(0, END)


#! Button Clear, Activated
def clear_fields(
    empid_entry,
    name_entry,
    email_entry,
    gender_combo,
    dob_entry,
    contact_entry,
    emp_type_combo,
    work_shift_combo,
    edu_type_combo,
    address_text,
    doj_entry,
    salary_entry,
    user_type_combo,
    password_entry,
    check,
):
    empid_entry.delete(0, END)
    name_entry.delete(0, END)
    email_entry.delete(0, END)
    gender_combo.set("Select Gender")
    from datetime import date

    dob_entry.set_date(date.today())
    contact_entry.delete(0, END)
    emp_type_combo.set("Select type")
    work_shift_combo.set("Select Shift")
    edu_type_combo.set("Select Education")
    address_text.delete("1.0", END)
    doj_entry.set_date(date.today())
    salary_entry.delete(0, END)
    user_type_combo.set("Select User Type")
    password_entry.delete(0, END)
    if check:
        employee_treeview.selection_remove(employee_treeview.selection())


#! update employee, Activated
def update_employee(
    empid,
    name,
    email,
    gender,
    dob,
    contact,
    emp_type,
    work_shift,
    education,
    address,
    doj,
    salary,
    user_type,
    password,
):
    selected = employee_treeview.selection()
    if not selected:
        messagebox.showerror("Error", "No employee selected")
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        address = address.strip()
        cursor.execute("USE inventory_system")
        cursor.execute("SELECT * from employees_data WHERE empid = %s", (empid,))
        current_data = cursor.fetchone()
        current_empid = current_data[1:]

        new_data = (
            name,
            email,
            gender,
            dob,
            contact,
            emp_type,
            work_shift,
            education,
            address,
            doj,
            salary,
            user_type,
            password,
        )

        if current_empid == new_data:
            messagebox.showerror("Error", "No changes detected")
            return

        cursor.execute(
            "UPDATE employees_data SET name = %s, email=%s, gender=%s, dob=%s, contact=%s, employment_type=%s, work_shift=%s, education=%s, address=%s, doj=%s, salary=%s, user_type=%s, password=%s WHERE empid = %s",
            (
                name,
                email,
                gender,
                dob,
                contact,
                emp_type,
                work_shift,
                education,
                address,
                doj,
                salary,
                user_type,
                password,
                empid,
            ),
        )
        connection.commit()
        treeview()
        messagebox.showinfo("Success", "Employee updated successfully")


def delete_employee():
    selected = employee_treeview.selection()
    if not selected:
        messagebox.showerror("Error", "No employee selected")
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        cursor.execute("USE inventory_system")
        empid = employee_treeview.item(selected)["values"][0]
        cursor.execute("DELETE FROM employees_data WHERE empid = %s", (empid,))
        connection.commit()
        treeview()
        messagebox.showinfo("Success", "Employee deleted successfully")


#!search employee
def search_employee(search_option, value):
    if search_option == "Search By: ":
        messagebox.showerror(
            "Keanggg hzz arn caption krom bro",
            "Please select a search option before you search",
        )
    elif value == "":
        messagebox.showerror("Keang tt hz", "Enter the value to search")
    else:
        cursor, connection = connect_database()
        if not cursor or not connection:
            return
        try:
            cursor.execute("use inventory_system")
            cursor.execute(
                f"SELECT * from employees_data WHERE {search_option} LIKE %s",
                f"%{value}%",
            )
            records = cursor.fetchall()
            employee_treeview.delete(*employee_treeview.get_children())
            for record in records:
                employee_treeview.insert("", END, value=record)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to search employee: {e}")
        finally:
            cursor.close()
            connection.close()


#! show all employee
def show_all():
    treeview()


def employee_form(window):
    add_home_button(window)
    global back_image, employees, employee_treeview
    # destroy old page if already exists
    try:
        employees.destroy()
    except:
        pass
    employees = Frame(window, bg="white", border=5, relief="groove")
    employees.place(relx=0.25, rely=0.18, relwidth=0.75, relheight=0.82)

    HeadingLabel = Label(
        employees,
        text="Employee Details",
        font=("Times New Roman", 20, "bold"),
        bg="#000033",
        fg="white",
    )
    HeadingLabel.pack(fill=X, ipady=10)

    # back button
    back_image = PhotoImage(file="back_button.png")
    back_image = back_image.subsample(5, 5)
    backButton = Button(
        employees, image=back_image, bg="white", border=0, command=employees.destroy
    )
    backButton.place(x=15, y=65)

    # top frame
    TopFrame = Frame(employees, bg="#C5BED1", border=0, relief="groove")
    TopFrame.place(relx=0.0020, rely=0.13, relwidth=0.9960, relheight=0.41)

    # search frame
    search_frame = Frame(TopFrame, bg="#C5BED1", border=0, relief="groove")
    search_frame.pack(pady=10)
    search_combo = ttk.Combobox(
        search_frame,
        values=(
            "EmpId",
            "Name",
            "Email",
        ),
        font=("Times New Roman", 12, "bold"),
        state="readonly",
    )
    search_combo.set("Search By: ")
    search_combo.grid(row=0, column=0, padx=20)

    # search entry
    search_entry = Entry(
        search_frame, font=("Times New Roman", 12, "bold"), bg="lightyellow"
    )
    search_entry.grid(row=0, column=1)

    # search button
    search_button = Button(
        search_frame,
        text="Search",
        font=("Times New Roman", 12, "bold"),
        bg="#00FF11",
        fg="black",
        border=1,
        relief="groove",
        cursor="hand2",
        command=lambda: search_employee(search_combo.get(), search_entry.get()),
    )
    search_button.grid(row=0, column=2, padx=20, ipadx=20)
    # show all button
    show_all_button = Button(
        search_frame,
        text="Show All",
        font=("Times New Roman", 12, "bold"),
        bg="#00FF11",
        fg="black",
        border=1,
        relief="groove",
        cursor="hand2",
        command=show_all,
    )
    show_all_button.grid(row=0, column=3, ipadx=10)

    # detail frame
    detail_frame = Frame(employees, bg="#D5D5D7", border=0, relief="groove")
    detail_frame.place(relx=0.0020, rely=0.55, relwidth=0.9960, relheight=0.41)

    #!Employee details label
    # *Employee ID
    empid_label = Label(
        detail_frame,
        text="Employee ID: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    empid_label.grid(row=0, column=0, padx=20, pady=10, sticky="w")
    empid_entry = Entry(
        detail_frame, font=("Times New Roman", 12, "bold"), bg="lightyellow"
    )
    empid_entry.grid(row=0, column=1, padx=20, pady=10)
    # *Employee Name
    name_Label = Label(
        detail_frame,
        text="Employee Name: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    name_Label.grid(row=0, column=2, padx=20, pady=10, sticky="w")
    name_entry = Entry(
        detail_frame, font=("Times New Roman", 12, "bold"), bg="lightyellow"
    )
    name_entry.grid(row=0, column=3, padx=20, pady=10)
    # *Employee Email
    email_Label = Label(
        detail_frame,
        text="Employee Email: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    email_Label.grid(row=0, column=4, padx=20, pady=10, sticky="w")
    email_entry = Entry(
        detail_frame, font=("Times New Roman", 12, "bold"), bg="lightyellow"
    )
    email_entry.grid(row=0, column=5, padx=20, pady=10)
    # *gender
    gender_Label = Label(
        detail_frame,
        text="Gender: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    gender_Label.grid(row=1, column=0, padx=20, pady=10, sticky="w")
    gender_combo = ttk.Combobox(
        detail_frame,
        values=("Male", "Female", "Other"),
        font=("Times New Roman", 12, "bold"),
        width=18,
        state="readonly",
    )
    gender_combo.set("Select Gender")
    gender_combo.grid(row=1, column=1)

    # *Date of Birth
    dob_Label = Label(
        detail_frame,
        text="Date of Birth: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    dob_Label.grid(row=1, column=2, padx=20, pady=10, sticky="w")
    dob_entry = DateEntry(
        detail_frame,
        width=18,
        font=("Times New Roman", 12, "bold"),
        background="darkred",
        foreground="white",
        borderwidth=3,
        state="readonly",
        date_pattern="dd-mm-yyyy",
    )
    dob_entry.grid(row=1, column=3, padx=20, pady=10)

    # *Date of Joining
    doj_Label = Label(
        detail_frame,
        text="Date of Joining: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    doj_Label.grid(row=1, column=4, padx=20, pady=10, sticky="w")
    doj_entry = DateEntry(
        detail_frame,
        width=18,
        font=("Times New Roman", 12, "bold"),
        background="darkred",
        foreground="white",
        borderwidth=3,
        state="readonly",
        date_pattern="dd-mm-yyyy",
    )
    doj_entry.grid(row=1, column=5, padx=20, pady=10)
    # *Employment Type
    emp_type_Label = Label(
        detail_frame,
        text="Employment Type: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    emp_type_Label.grid(row=2, column=0, padx=20, pady=10, sticky="w")
    emp_type_combo = ttk.Combobox(
        detail_frame,
        values=("Full-time", "Part-time", "Contract", "Intern"),
        font=("Times New Roman", 12, "bold"),
        width=18,
        state="readonly",
    )
    emp_type_combo.set("Select Type")
    emp_type_combo.grid(row=2, column=1, padx=20, pady=10)
    # *Education
    edu_type_Label = Label(
        detail_frame,
        text="Education: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    edu_type_Label.grid(row=2, column=2, padx=20, pady=10, sticky="w")
    edu_type_combo = ttk.Combobox(
        detail_frame,
        values=("None", "High School", "Bachelor", "Master", "PhD"),
        font=("Times New Roman", 12, "bold"),
        width=18,
        state="readonly",
    )
    edu_type_combo.set("Select Education")
    edu_type_combo.grid(row=2, column=3, padx=20, pady=10)
    # *Work Shift
    work_shift_Label = Label(
        detail_frame,
        text="Work Shift: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    work_shift_Label.grid(row=2, column=4, padx=20, pady=10, sticky="w")
    work_shift_combo = ttk.Combobox(
        detail_frame,
        values=(
            "Morning(7:00 AM - 3:00 PM)",
            "Evening(3:00 PM - 11:00 PM)",
            "Night(11:00 PM - 7:00 AM)",
        ),
        font=("Times New Roman", 12, "bold"),
        width=18,
        state="readonly",
    )
    work_shift_combo.set("Select Shift")
    work_shift_combo.grid(row=2, column=5, padx=20, pady=10)
    # *address
    address_Label = Label(
        detail_frame,
        text="Address: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    address_Label.grid(row=3, column=0, padx=20, pady=10, sticky="w")
    address_text = Text(
        detail_frame,
        width=20,
        height=4,
        font=("Times New Roman", 12, "bold"),
        bg="lightyellow",
        border=1,
        relief="groove",
    )
    address_text.grid(row=3, column=1, padx=20, pady=10, rowspan=2)
    # *Contact
    contact_Label = Label(
        detail_frame,
        text="Contact: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    contact_Label.grid(row=3, column=2, padx=20, pady=10, sticky="w")
    contact_entry = Entry(
        detail_frame, font=("Times New Roman", 12, "bold"), bg="lightyellow"
    )
    contact_entry.grid(row=3, column=3, padx=20, pady=10)
    # *User Type
    user_type_Label = Label(
        detail_frame,
        text="User Type: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    user_type_Label.grid(row=4, column=2, padx=20, pady=10, sticky="w")
    user_type_combo = ttk.Combobox(
        detail_frame,
        values=("Admin", "Employee"),
        font=("Times New Roman", 12, "bold"),
        width=18,
        state="readonly",
    )
    user_type_combo.set("Select User Type")
    user_type_combo.grid(row=4, column=3, padx=20, pady=10)
    # *Salary
    salary_Label = Label(
        detail_frame,
        text="Salary: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    salary_Label.grid(row=3, column=4, padx=20, pady=10, sticky="w")
    salary_entry = Entry(
        detail_frame, font=("Times New Roman", 12, "bold"), bg="lightyellow"
    )
    salary_entry.grid(row=3, column=5, padx=20, pady=10)
    # *Password
    password_Label = Label(
        detail_frame,
        text="Password: ",
        font=("Times New Roman", 12, "bold"),
        bg="#D5D5D7",
    )
    password_Label.grid(row=4, column=4, padx=20, pady=10, sticky="w")
    password_entry = Entry(
        detail_frame, font=("Times New Roman", 12, "bold"), bg="lightyellow", show="*"
    )
    password_entry.grid(row=4, column=5, padx=20, pady=10)

    #!butons add, update, delete, clear
    button_frame = Frame(detail_frame, bg="#D5D5D7", border=0, relief="groove")
    button_frame.grid(row=5, column=0, columnspan=6, pady=20)

    # * ADD Button
    add_button = Button(
        button_frame,
        text="Add",
        font=("Times New Roman", 12, "bold"),
        bg="#520091",
        fg="white",
        border=5,
        relief="groove",
        cursor="hand2",
        command=lambda: add_employee(
            empid_entry.get(),
            name_entry.get(),
            email_entry.get(),
            gender_combo.get(),
            dob_entry.get(),
            contact_entry.get(),
            emp_type_combo.get(),
            work_shift_combo.get(),
            edu_type_combo.get(),
            address_text.get("1.0", END),
            doj_entry.get(),
            salary_entry.get(),
            user_type_combo.get(),
            password_entry.get(),
        ),
    )
    add_button.grid(row=0, column=0, padx=20, ipadx=20)

    # * Update Button
    update_button = Button(
        button_frame,
        text="Update",
        font=("Times New Roman", 12, "bold"),
        bg="#520091",
        fg="white",
        border=5,
        relief="groove",
        cursor="hand2",
        command=lambda: update_employee(
            empid_entry.get(),
            name_entry.get(),
            email_entry.get(),
            gender_combo.get(),
            dob_entry.get(),
            contact_entry.get(),
            emp_type_combo.get(),
            work_shift_combo.get(),
            edu_type_combo.get(),
            address_text.get("1.0", END),
            doj_entry.get(),
            salary_entry.get(),
            user_type_combo.get(),
            password_entry.get(),
        ),
    )
    update_button.grid(row=0, column=1, padx=20, ipadx=20)

    # * Delete Button
    delete_button = Button(
        button_frame,
        text="Delete",
        font=("Times New Roman", 12, "bold"),
        bg="#520091",
        fg="white",
        border=5,
        relief="groove",
        cursor="hand2",
        command=lambda: delete_employee(),
    )
    delete_button.grid(row=0, column=2, padx=20, ipadx=20)

    # * Clear Button
    clear_button = Button(
        button_frame,
        text="Clear",
        font=("Times New Roman", 12, "bold"),
        bg="#520091",
        fg="white",
        border=5,
        relief="groove",
        cursor="hand2",
        command=lambda: clear_fields(
            empid_entry,
            name_entry,
            email_entry,
            gender_combo,
            dob_entry,
            contact_entry,
            emp_type_combo,
            work_shift_combo,
            edu_type_combo,
            address_text,
            doj_entry,
            salary_entry,
            user_type_combo,
            password_entry,
            True,
        ),
    )
    clear_button.grid(row=0, column=3, padx=20, ipadx=20)

    # horizontal scrollbar
    horizontal_scrollbar = Scrollbar(TopFrame, orient=HORIZONTAL)
    vertical_scrollbar = Scrollbar(TopFrame, orient=VERTICAL)
    # treeview frame
    employee_treeview = ttk.Treeview(
        TopFrame,
        columns=(
            "id",
            "name",
            "email",
            "gender",
            "dob",
            "contact",
            "employment_type",
            "work_shift",
            "education",
            "address",
            "doj",
            "salary",
            "user_type",
            "password",
        ),
        show="headings",
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set,
    )
    horizontal_scrollbar.pack(side=BOTTOM, fill=X)
    vertical_scrollbar.pack(side=RIGHT, fill=Y)
    horizontal_scrollbar.config(command=employee_treeview.xview)

    employee_treeview.pack(fill=BOTH, expand=1)
    employee_treeview.heading("id", text="ID")
    employee_treeview.heading("name", text="Name")
    employee_treeview.heading("email", text="Email")
    employee_treeview.heading("gender", text="Gender")
    employee_treeview.heading("dob", text="Date of Birth")
    employee_treeview.heading("contact", text="Contact")
    employee_treeview.heading("employment_type", text="Employment Type")
    employee_treeview.heading("education", text="Education")
    employee_treeview.heading("work_shift", text="Work Shift")
    employee_treeview.heading("address", text="Address")
    employee_treeview.heading("doj", text="Date of Joining")
    employee_treeview.heading("user_type", text="User Type")
    employee_treeview.heading("salary", text="Salary")
    employee_treeview.heading("password", text="Password")

    employee_treeview.column("id", width=60, anchor=CENTER, stretch=True)
    employee_treeview.column("name", width=150, anchor=CENTER, stretch=True)
    employee_treeview.column("email", width=220, anchor=CENTER, stretch=True)
    employee_treeview.column("gender", width=100, anchor=CENTER, stretch=True)
    employee_treeview.column("dob", width=130, anchor=CENTER, stretch=True)
    employee_treeview.column("contact", width=140, anchor=CENTER, stretch=True)
    employee_treeview.column("doj", width=130, anchor=CENTER, stretch=True)
    employee_treeview.column("employment_type", width=160, anchor=CENTER, stretch=True)
    employee_treeview.column("education", width=150, anchor=CENTER, stretch=True)
    employee_treeview.column("work_shift", width=180, anchor=CENTER, stretch=True)
    employee_treeview.column("address", width=250, anchor=CENTER, stretch=True)
    employee_treeview.column("doj", width=130, anchor=CENTER, stretch=True)
    employee_treeview.column("user_type", width=120, anchor=CENTER, stretch=True)
    employee_treeview.column("salary", width=120, anchor=CENTER, stretch=True)
    employee_treeview.column("password", width=120, anchor=CENTER, stretch=True)

    treeview()
    employee_treeview.bind(
        "<ButtonRelease-1>",
        lambda event: select_data(
            event,
            empid_entry,
            name_entry,
            email_entry,
            gender_combo,
            dob_entry,
            contact_entry,
            emp_type_combo,
            work_shift_combo,
            edu_type_combo,
            address_text,
            doj_entry,
            salary_entry,
            user_type_combo,
            password_entry,
        ),
    )


create_database_table()
