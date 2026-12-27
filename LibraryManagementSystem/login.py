import tkinter as tk
from tkinter import messagebox
from database import query
from dashboard import Dashboard

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.title("Library Management System - Login")
        self.win.geometry("420x300")
        self.win.resizable(False, False)
        self.win.protocol("WM_DELETE_WINDOW", root.destroy)

        tk.Label(self.win, text="LIBRARY MANAGEMENT SYSTEM",
                 font=("Arial", 18, "bold")).pack(pady=(30, 25))

        form = tk.Frame(self.win)
        form.pack()

        tk.Label(form, text="Username", font=("Arial", 11)).grid(row=0, column=0, padx=8, pady=8, sticky="e")
        self.username = tk.Entry(form, width=25)
        self.username.grid(row=0, column=1, padx=8, pady=8)

        tk.Label(form, text="Password", font=("Arial", 11)).grid(row=1, column=0, padx=8, pady=8, sticky="e")
        self.password = tk.Entry(form, width=25, show="*")
        self.password.grid(row=1, column=1, padx=8, pady=8)

        tk.Button(self.win, text="Login", width=18, command=self.login).pack(pady=18)
        tk.Label(self.win, text="Default: admin / admin123",
                 fg="gray").pack()

        self.password.bind("<Return>", lambda e: self.login())
        self.username.focus()

    def login(self):
        username = self.username.get().strip()
        password = self.password.get()

        if not username or not password:
            messagebox.showwarning("Login", "Please enter username and password.")
            return

        rows = query("SELECT * FROM users WHERE username=? AND password=?",
                     (username, password))
        if rows:
            self.win.destroy()
            Dashboard(self.root, username)
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")
