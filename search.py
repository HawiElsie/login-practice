import tkinter as tk
from tkinter import messagebox
import pymysql

#Database Configuration
DB_CONFIG = {
    'user': 'root',
    'host': 'localhost',
    'database': 'login',
    'password': 'Your password'
}

#Global variable to track current user
logged_in_username = None


#Search user function
def search_user():
    search_window = tk.Toplevel()
    search_window.title("Search User")
    search_window.geometry("300x200")

    tk.Label(search_window, text="Enter User ID:", font=("Arial", 12)).pack(pady=5)
    user_id_entry = tk.Entry(search_window)
    user_id_entry.pack()

    def do_search():
        user_id = user_id_entry.get().strip()
        if not user_id:
            messagebox.showerror("Error", "Please enter a User ID!")
            return

        try:
            con = pymysql.connect(**DB_CONFIG)
            cursor = con.cursor()

            cursor.execute("SELECT fullname, username FROM users WHERE id=%s", (user_id,))
            result = cursor.fetchone()

            if result:
                fullname, username = result
                messagebox.showinfo("User Found", f"Full Name: {fullname}\nUsername: {username}")
            else:
                messagebox.showerror("Not Found", "No user found with that ID.")

        except pymysql.Error as e:
            messagebox.showerror("Database Error", str(e))

        finally:
            #Connect to database
            if 'cursor' in locals(): cursor.close()
            if 'con' in locals(): con.close()

    tk.Button(search_window, text="Search", command=do_search).pack(pady=10)


#Update Function
def update_account():
    global logged_in_username

    try:
        #Connect to database
        con = pymysql.connect(**DB_CONFIG)
        cursor = con.cursor()

        #Current username and name for prefill
        cursor.execute("SELECT fullname, username FROM users WHERE username=%s", (logged_in_username,))
        user_data = cursor.fetchone()

        if not user_data:
            messagebox.showerror("Error", "User ID not found!")
            return

        fullname_current, username_current = user_data

    except pymysql.Error as e:
        messagebox.showerror("Database Error", str(e))
        return

    finally:
        #Close db connection
        if 'cursor' in locals(): cursor.close()
        if 'con' in locals(): con.close()

    #Update page
    update_window = tk.Toplevel()
    update_window.title("Update Account")
    update_window.geometry("300x250")

    tk.Label(update_window, text="Update your details", font=("Arial", 12)).pack(pady=5)

    tk.Label(update_window, text="Full Name:").pack()
    fullname_entry = tk.Entry(update_window)
    fullname_entry.insert(0, fullname_current)
    fullname_entry.pack()

    tk.Label(update_window, text="Username:").pack()
    username_entry = tk.Entry(update_window)
    username_entry.insert(0, username_current)
    username_entry.pack()

    tk.Label(update_window, text="Password:").pack()
    password_entry = tk.Entry(update_window, show="*")
    password_entry.pack()

    def save_updates():
        global logged_in_username

        #Get details from entry
        fullname = fullname_entry.get().strip()
        username = username_entry.get().strip()
        password = password_entry.get().strip()

        #Check at least one field is filled 
        if not fullname or not username:
            messagebox.showerror("Error", "Please fill in at least one field!")
            return

        try:
            #Connect to the database
            con = pymysql.connect(**DB_CONFIG)
            cursor = con.cursor()

            updates = ["fullname=%s", "username=%s"]
            values = [fullname, username]

            if password:
                updates.append("password=%s")
                values.append(password)

            values.append(logged_in_username)

            update_query = f"UPDATE users SET {', '.join(updates)} WHERE username=%s"
            cursor.execute(update_query, tuple(values))
            con.commit()

            messagebox.showinfo("Success", "Account updated successfully!")

            #Update global username if changed
            logged_in_username = username

            update_window.destroy()

        except pymysql.Error as e:
            messagebox.showerror("Database Error", str(e))

        finally:
            #Close db connection
            if 'cursor' in locals(): cursor.close()
            if 'con' in locals(): con.close()

    tk.Button(update_window, text="Save Changes", command=save_updates).pack(pady=10)


#Delete Function
def delete_account(dashboard):
    global logged_in_username

    #Confirm user wants to delete account
    confirm = messagebox.askyesno("Delete Account", "Are you sure you want to delete your account?")
    if not confirm:
        return

    try:
        #Connect to database
        con = pymysql.connect(**DB_CONFIG)
        cursor = con.cursor()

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
    dashboard.geometry("300x250")

    tk.Label(dashboard, text=f"Welcome, {fullname}!", font=("Arial", 14)).pack(pady=10)

    #Search button
    tk.Button(dashboard, text="Search User", command=search_user).pack(pady=10)

    #Update button
    tk.Button(dashboard, text="Update Account", command=update_account).pack(pady=10)

    #Delete button
    tk.Button(dashboard, text="Delete Account", fg="red",
              command=lambda: delete_account(dashboard)).pack(pady=10)
    
    #Logout button
    tk.Button(dashboard, text="Logout", command=lambda: [dashboard.destroy(), root.deiconify()]).pack(pady=5)


#Login function
def login():
    global logged_in_username

    #Get username and password from entry
    username = entry_username.get().strip()
    password = entry_password.get().strip()

    #Check if any field is empty
    if not username or not password:
        messagebox.showerror("Error", "Enter both username and password!")
        return

    try:
        #Connect to database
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
def register_user(window, reg_fullname_entry, reg_username_entry, reg_password_entry):
    fullname = reg_fullname_entry.get().strip()
    username = reg_username_entry.get().strip()
    password = reg_password_entry.get().strip()

    #Check if any field is empty
    if not fullname or not username or not password:
        messagebox.showerror("Registration Error", "All fields are required!")
        return

    try:
        #Connect to the database
        con = pymysql.connect(**DB_CONFIG)
        cursor = con.cursor()

        #Check if username already exists
        cursor.execute("SELECT username FROM users WHERE username=%s", (username,))
        if cursor.fetchone():
            messagebox.showerror("Error", "Username already exists!")
            return

        #Insert new user into users table
        cursor.execute("INSERT INTO users (fullname, username, password) VALUES (%s, %s, %s)",
                       (fullname, username, password))
        con.commit()

        messagebox.showinfo("Success", "Account created! You can now log in.")
        window.destroy()

    except pymysql.Error as e:
        con.rollback()
        messagebox.showerror("Database Error", str(e))

    finally:
        #Close db connection
        if 'cursor' in locals(): cursor.close()
        if 'con' in locals(): con.close()


#Signup page
def open_signup_page():
    signup_window = tk.Toplevel(root)
    signup_window.title("Sign Up")
    signup_window.geometry("350x250")
    signup_window.transient(root)
    signup_window.grab_set()

    tk.Label(signup_window, text="Full Name").pack(pady=5)
    fullname_entry = tk.Entry(signup_window)
    fullname_entry.pack()

    tk.Label(signup_window, text="Username").pack(pady=5)
    username_entry = tk.Entry(signup_window)
    username_entry.pack()

    tk.Label(signup_window, text="Password").pack(pady=5)
    password_entry = tk.Entry(signup_window, show="*")
    password_entry.pack()

    tk.Button(signup_window, text="Register",
              command=lambda: register_user(signup_window, fullname_entry, username_entry, password_entry)
    ).pack(pady=10)


#Login page
root = tk.Tk()
root.title("Login Page")
root.geometry("300x200")

tk.Label(root, text="Username").pack(pady=5)
entry_username = tk.Entry(root)
entry_username.pack()

tk.Label(root, text="Password").pack(pady=5)
entry_password = tk.Entry(root, show="*")
entry_password.pack()

tk.Button(root, text="Login", command=login).pack(pady=10)
tk.Button(root, text="Sign Up", command=open_signup_page).pack()

root.mainloop()
