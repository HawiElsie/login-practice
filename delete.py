import tkinter as tk
from tkinter import messagebox
import pymysql

#Database Configuration
DB_CONFIG = {
    'user': 'root',
    'host': 'localhost',
    'database': 'login',
    'password': 'EL42622481sie'
}

#Global variable to track current user
logged_in_username = None

#Delete account function
def delete_account(dashboard):
    global logged_in_username

    #Confirm user wants to delete account
    confirm = messagebox.askyesno("Delete Account", "Are you sure you want to delete your account?")
    if not confirm: #If user clicks no exit function
        return

    try:
        #Connect to database
        con = pymysql.connect(**DB_CONFIG)
        cursor = con.cursor()

        # Delete the user from the database
        cursor.execute("DELETE FROM users WHERE username=%s", (logged_in_username,))
        con.commit()

        messagebox.showinfo("Account Deleted", "Your account has been deleted.")

        dashboard.destroy()
        root.deiconify()

    except pymysql.Error as e:
        messagebox.showerror("Database Error", str(e))

    finally:
        #Close db connection
        if 'cursor' in locals(): cursor.close()
        if 'con' in locals(): con.close()


#Welcome page
def open_dashboard(fullname):
    dashboard = tk.Toplevel(root)
    dashboard.title("Dashboard")

    tk.Label(dashboard, text=f"Welcome, {fullname}!", font=("Arial", 14)).pack(pady=10)

    #Delete button
    tk.Button(dashboard, text="Delete Account", fg="red",
              command=lambda: delete_account(dashboard)).pack(pady=20)

    #Logout button
    tk.Button(dashboard, text="Logout", command=lambda: [dashboard.destroy(), root.deiconify()]).pack(pady=5)


#Login Function
def login():
    global logged_in_username

    #Get username and password from entry
    username = entry_username.get().strip()
    password = entry_password.get().strip()

    #Check's if any of the fields is empty
    if not username or not password:
        messagebox.showerror("Error", "Enter both username and password!")
        return

    try:
        #Connect to the database
        con = pymysql.connect(**DB_CONFIG)
        cursor = con.cursor()

        #Check if username and password match in the db
        cursor.execute("SELECT fullname FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()

        if user:
            logged_in_username = username
            root.withdraw()
            open_dashboard(user[0])
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    except pymysql.Error as e:
        messagebox.showerror("Database Error", str(e))

    finally:
        #Close db connection
        if 'cursor' in locals(): cursor.close()
        if 'con' in locals(): con.close()


#Sign Up Function
def register_user(signup_window, reg_username_entry, reg_password_entry, reg_fullname_entry):
    #Get data entered in register box
    username = reg_username_entry.get().strip()
    password = reg_password_entry.get().strip()
    fullname = reg_fullname_entry.get().strip()

    #Check's if any field is empty
    if not username or not password or not fullname:
        messagebox.showerror("Registration Error", "All fields are required.")
        return

    try:
        #Connect to the database
        con = pymysql.connect(**DB_CONFIG)
        cursor = con.cursor()

        # Check if username already exists in db
        cursor.execute("SELECT username FROM users WHERE username=%s", (username,))
        if cursor.fetchone():
            messagebox.showerror("Error", "Username already exists.")
            return

        # Insert new user into the users table
        insert_query = "INSERT INTO users (username, password, fullname) VALUES (%s, %s, %s)"
        cursor.execute(insert_query, (username, password, fullname))
        con.commit()

        messagebox.showinfo("Registration Successful", "Account created successfully!")
        signup_window.destroy()

    except pymysql.Error as e:
        messagebox.showerror("Database Error", f"Registration failed: {e}")
        con.rollback()

    #Close db connection
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'con' in locals() and con:
            con.close()

#Signup window
def open_signup_page():
    #Opens new window for registration
    signup_window = tk.Toplevel(root) 
    signup_window.title("Sign Up")
    signup_window.geometry("350x250")
    signup_window.transient(root)
    signup_window.grab_set()

    tk.Label(signup_window, text="Full Name:").pack(pady=5)
    reg_fullname_entry = tk.Entry(signup_window, width=30)
    reg_fullname_entry.pack()

    tk.Label(signup_window, text="Username:").pack(pady=5)
    reg_username_entry = tk.Entry(signup_window, width=30)
    reg_username_entry.pack()

    tk.Label(signup_window, text="Password:").pack(pady=5)
    reg_password_entry = tk.Entry(signup_window, show="*", width=30)
    reg_password_entry.pack()

    tk.Button(signup_window, text="Register",
              command=lambda: register_user(signup_window, reg_username_entry, reg_password_entry, reg_fullname_entry)).pack(pady=15)


#Login page
root = tk.Tk()
root.title("Login Page")
root.geometry("300x200")

tk.Label(root, text="Username:").pack(pady=5)
entry_username = tk.Entry(root)
entry_username.pack()

tk.Label(root, text="Password:").pack(pady=5)
entry_password = tk.Entry(root, show="*")
entry_password.pack()

tk.Button(root, text="Login", command=login).pack(pady=(15, 5))
tk.Button(root, text="Sign Up", command=open_signup_page).pack(pady=5)

root.mainloop()