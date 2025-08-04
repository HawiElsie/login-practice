import tkinter as tk
from tkinter import messagebox
import pymysql 

def login():
    username = entry_username.get().strip()
    password = entry_password.get().strip()

    if not username or not password:
        messagebox.showerror("Error", "Enter both username and password.")
        return

    try:
        con = pymysql.connect(
            user='root',
            host='localhost',
            database='login',
            password='EL42622481sie'
        )
        cursor = con.cursor()
        cursor.execute("SELECT fullname FROM users WHERE username=%s AND password=%s", (username, password))
        result = cursor.fetchone()

        if result:
            fullname = result[0]
            messagebox.showinfo("Login Successful", f"Welcome {fullname}")
        else:
            messagebox.showerror("Failed", "Invalid username or password.")

        cursor.close()
        con.close()

    except Exception as e:
        messagebox.showerror("Database Error", str(e))


root = tk.Tk()
root.title("Login Page")
root.geometry("300x200")

tk.Label(root, text="Username:").pack(pady=5)
entry_username = tk.Entry(root)
entry_username.pack()

tk.Label(root, text="Password:").pack(pady=5)
entry_password = tk.Entry(root, show="*")
entry_password.pack()

tk.Button(root, text="Login", command=login).pack(pady=20)

root.mainloop()