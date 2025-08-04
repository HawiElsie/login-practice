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

#Global variable for current user
logged_in_username = None


#Update logged in user
def update_current_user():
    global logged_in_username

    try:
        #Connect to database
        con = pymysql.connect(**DB_CONFIG)
        cursor = con.cursor()
        cursor.execute("SELECT fullname, username FROM users WHERE username=%s", (logged_in_username,))
        user_data = cursor.fetchone()

        if not user_data:
            messagebox.showerror("Error", "User not found!")
            return

        fullname_current, username_current = user_data

    except pymysql.Error as e:
        messagebox.showerror("Database Error", str(e))
        return
    
    finally:
        #Close db connection
        if 'cursor' in locals(): cursor.close()
        if 'con' in locals(): con.close()

    open_update_window(logged_in_username, fullname_current, username_current)


#Update page
def open_update_window(username_target, fullname_current, username_current):
    update_window = tk.Toplevel()
    update_window.title("Update Account")
    update_window.geometry("300x250")

    tk.Label(update_window, text="Update User Details", font=("Arial", 12)).pack(pady=5)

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

        #Get details from entry
        fullname = fullname_entry.get().strip()
        username_new = username_entry.get().strip()
        password = password_entry.get().strip()

        if not fullname or not username_new:
            messagebox.showerror("Error", "Name and Username cannot be empty!")
            return

        try:
            #Connect to database
            con = pymysql.connect(**DB_CONFIG)
            cursor = con.cursor()

            updates = ["fullname=%s", "username=%s"]
            values = [fullname, username_new]

            if password:
                updates.append("password=%s")
                values.append(password)

            values.append(username_target)

            update_query = f"UPDATE users SET {', '.join(updates)} WHERE username=%s"
            cursor.execute(update_query, tuple(values))
            con.commit()

            messagebox.showinfo("Success", "Account updated successfully!")
            update_window.destroy()

            # Update global username if changed
            global logged_in_username
            if username_target == logged_in_username:
                logged_in_username = username_new

        except pymysql.Error as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            #Close db connectiom
            if 'cursor' in locals(): cursor.close()
            if 'con' in locals(): con.close()

    tk.Button(update_window, text="Save Changes", command=save_updates).pack(pady=10)

#Search & update different user
def search_and_update_user():
    search_window = tk.Toplevel()
    search_window.title("Search User")
    search_window.geometry("350x250")

    tk.Label(search_window, text="Enter Username or Full Name:", font=("Arial", 12)).pack(pady=5)
    search_entry = tk.Entry(search_window)
    search_entry.pack()

    #Variables for navigation
    results = []
    index = [0]

    #Display result function
    def display_result(i):
        if results:
            username_found, fullname_found = results[i]
            result_label.config(text=f"{fullname_found} ({username_found})")
            update_button.config(state="normal")
        else:
            result_label.config(text="No user found.")
            update_button.config(state="disabled")

    #Next and previous navigation
    def next_result():
        if results:
            index[0] = (index[0] + 1) % len(results)
            display_result(index[0])

    def prev_result():
        if results:
            index[0] = (index[0] - 1) % len(results)
            display_result(index[0])

    def do_search():
        query_text = search_entry.get().strip()
        if not query_text:
            messagebox.showerror("Error", "Please enter a Username or Full Name!")
            return

        try:
            con = pymysql.connect(**DB_CONFIG)
            cursor = con.cursor()

            #Search by username or fullname
            sql = "SELECT username, fullname FROM users WHERE username LIKE '" + query_text + "%' OR fullname LIKE '" + query_text + "%'"
            cursor.execute(sql)
            data = cursor.fetchall()

            results.clear()
            results.extend(data)
            index[0] = 0

            display_result(index[0])

        except pymysql.Error as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if 'cursor' in locals(): cursor.close()
            if 'con' in locals(): con.close()

    def update_selected_user():
        if results:
            username_found, fullname_found = results[index[0]]
            search_window.destroy()
            open_update_window(username_found, fullname_found, username_found)

    #Result display label
    result_label = tk.Label(search_window, text="", font=("Arial", 10))
    result_label.pack(pady=10)

    #Previous & Next buttons
    nav_frame = tk.Frame(search_window)
    nav_frame.pack(pady=5)
    prev_button = tk.Button(nav_frame, text="<< Previous", command=prev_result)
    next_button = tk.Button(nav_frame, text="Next >>", command=next_result)
    prev_button.grid(row=0, column=0, padx=10)
    next_button.grid(row=0, column=1, padx=10)

    #Search button
    tk.Button(search_window, text="Search", command=do_search).pack(pady=5)

    #Update button
    update_button = tk.Button(search_window, text="Update User", state="disabled", command=update_selected_user)
    update_button.pack(pady=10)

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

    #Update button
    tk.Button(dashboard, text="Update My Account", command=update_current_user).pack(pady=10)

    #Search button
    tk.Button(dashboard, text="Search User", command=search_and_update_user).pack(pady=10)

    #Delete button
    tk.Button(dashboard, text="Delete My Account", fg="red",
              command=lambda: delete_account(dashboard)).pack(pady=10)
    
    #Logout button
    tk.Button(dashboard, text="Logout", command=lambda: [dashboard.destroy(), root.deiconify()]).pack(pady=5)

# Login function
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
        messagebox.showerror("Error", "All fields are required!")
        return

    try:
        #Connect to database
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

#Auto move login around the screen
x_velocity = 3
y_velocity = 3

def move_login_window():
    global x_velocity, y_velocity

    # Ensure window is drawn and positions are correct
    root.update_idletasks()

    #Get current position and size
    x = root.winfo_x()
    y = root.winfo_y()
    win_width = root.winfo_width()
    win_height = root.winfo_height()
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    #Calculate new position
    x += x_velocity
    y += y_velocity

#Bounce off edges
    if x <= 0 or x + win_width >= screen_width:
        x_velocity *= -1
    if y <= 0 or y + win_height >= screen_height:
        y_velocity *= -1

    # Move window
    root.geometry(f"+{x}+{y}")
    root.after(30, move_login_window)  # repeat every 30ms

#Start movement shortly after GUI launches
root.after(1000, move_login_window)

root.mainloop()
