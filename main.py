import tkinter as tk
from tkinter import messagebox
from database import init_db
from login import LoginWindow

def main():
    init_db()
    root = tk.Tk()
    root.withdraw()
    LoginWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()
