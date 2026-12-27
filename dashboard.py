import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from database import query, execute

class Dashboard:
    def __init__(self, root, username):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.title("Library Management System - Dashboard")
        self.win.geometry("1050x680")
        self.win.minsize(900, 600)
        self.win.protocol("WM_DELETE_WINDOW", root.destroy)

        header = tk.Frame(self.win, padx=20, pady=15)
        header.pack(fill="x")
        tk.Label(header, text="Library Management System",
                 font=("Arial", 22, "bold")).pack(side="left")
        tk.Label(header, text=f"Logged in: {username}",
                 font=("Arial", 11)).pack(side="right")

        self.notebook = ttk.Notebook(self.win)
        self.notebook.pack(fill="both", expand=True, padx=15, pady=10)

        self.books_tab()
        self.members_tab()
        self.issue_tab()
        self.refresh_all()

    def books_tab(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="Books")

        form = ttk.LabelFrame(tab, text="Add Book", padding=10)
        form.pack(fill="x")

        self.b_title = tk.Entry(form, width=28)
        self.b_author = tk.Entry(form, width=22)
        self.b_category = tk.Entry(form, width=18)
        self.b_isbn = tk.Entry(form, width=18)
        self.b_qty = tk.Entry(form, width=8)

        labels = ["Title", "Author", "Category", "ISBN", "Quantity"]
        entries = [self.b_title, self.b_author, self.b_category, self.b_isbn, self.b_qty]
        for i, (label, entry) in enumerate(zip(labels, entries)):
            ttk.Label(form, text=label).grid(row=0, column=i, padx=5)
            entry.grid(row=1, column=i, padx=5, pady=5)

        ttk.Button(form, text="Add Book", command=self.add_book).grid(row=1, column=5, padx=8)

        cols = ("id", "title", "author", "category", "isbn", "quantity", "available")
        self.books_tree = ttk.Treeview(tab, columns=cols, show="headings", height=18)
        headings = ["ID", "Title", "Author", "Category", "ISBN", "Quantity", "Available"]
        widths = [50, 220, 160, 120, 130, 80, 80]
        for col, heading, width in zip(cols, headings, widths):
            self.books_tree.heading(col, text=heading)
            self.books_tree.column(col, width=width)
        self.books_tree.pack(fill="both", expand=True, pady=10)

        ttk.Button(tab, text="Delete Selected Book", command=self.delete_book).pack(anchor="e")

    def members_tab(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="Members")

        form = ttk.LabelFrame(tab, text="Add Member", padding=10)
        form.pack(fill="x")

        self.m_name = tk.Entry(form, width=28)
        self.m_phone = tk.Entry(form, width=18)
        self.m_email = tk.Entry(form, width=28)

        for i, (label, entry) in enumerate([
            ("Name", self.m_name), ("Phone", self.m_phone), ("Email", self.m_email)
        ]):
            ttk.Label(form, text=label).grid(row=0, column=i, padx=5)
            entry.grid(row=1, column=i, padx=5, pady=5)

        ttk.Button(form, text="Add Member", command=self.add_member).grid(row=1, column=3, padx=10)

        cols = ("id", "name", "phone", "email")
        self.members_tree = ttk.Treeview(tab, columns=cols, show="headings", height=20)
        for col, heading, width in zip(cols, ["ID", "Name", "Phone", "Email"], [60, 280, 180, 300]):
            self.members_tree.heading(col, text=heading)
            self.members_tree.column(col, width=width)
        self.members_tree.pack(fill="both", expand=True, pady=10)

        ttk.Button(tab, text="Delete Selected Member", command=self.delete_member).pack(anchor="e")

    def issue_tab(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="Issue / Return")

        top = ttk.LabelFrame(tab, text="Issue Book", padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="Book").grid(row=0, column=0, padx=5)
        self.book_combo = ttk.Combobox(top, width=45, state="readonly")
        self.book_combo.grid(row=0, column=1, padx=5)

        ttk.Label(top, text="Member").grid(row=0, column=2, padx=5)
        self.member_combo = ttk.Combobox(top, width=35, state="readonly")
        self.member_combo.grid(row=0, column=3, padx=5)

        ttk.Button(top, text="Issue Book", command=self.issue_book).grid(row=0, column=4, padx=10)

        cols = ("id", "book", "member", "issue_date", "return_date", "status")
        self.issues_tree = ttk.Treeview(tab, columns=cols, show="headings", height=18)
        for col, heading, width in zip(
            cols,
            ["ID", "Book", "Member", "Issue Date", "Return Date", "Status"],
            [50, 250, 220, 120, 120, 100]
        ):
            self.issues_tree.heading(col, text=heading)
            self.issues_tree.column(col, width=width)
        self.issues_tree.pack(fill="both", expand=True, pady=10)

        ttk.Button(tab, text="Return Selected Book", command=self.return_book).pack(anchor="e")

    def add_book(self):
        title = self.b_title.get().strip()
        author = self.b_author.get().strip()
        category = self.b_category.get().strip()
        isbn = self.b_isbn.get().strip()

        try:
            qty = int(self.b_qty.get())
        except ValueError:
            messagebox.showerror("Error", "Quantity must be a number.")
            return

        if not title or not author or qty < 1:
            messagebox.showwarning("Error", "Title, author and valid quantity are required.")
            return

        execute("""INSERT INTO books(title, author, category, isbn, quantity, available)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (title, author, category, isbn, qty, qty))
        for e in [self.b_title, self.b_author, self.b_category, self.b_isbn, self.b_qty]:
            e.delete(0, tk.END)
        self.refresh_all()

    def delete_book(self):
        item = self.books_tree.selection()
        if not item:
            messagebox.showwarning("Books", "Select a book first.")
            return
        book_id = self.books_tree.item(item[0])["values"][0]
        active = query("SELECT id FROM issues WHERE book_id=? AND status='Issued'", (book_id,))
        if active:
            messagebox.showerror("Books", "This book is currently issued.")
            return
        execute("DELETE FROM books WHERE id=?", (book_id,))
        self.refresh_all()

    def add_member(self):
        name = self.m_name.get().strip()
        phone = self.m_phone.get().strip()
        email = self.m_email.get().strip()

        if not name:
            messagebox.showwarning("Members", "Member name is required.")
            return

        execute("INSERT INTO members(name, phone, email) VALUES (?, ?, ?)",
                (name, phone, email))
        self.m_name.delete(0, tk.END)
        self.m_phone.delete(0, tk.END)
        self.m_email.delete(0, tk.END)
        self.refresh_all()

    def delete_member(self):
        item = self.members_tree.selection()
        if not item:
            messagebox.showwarning("Members", "Select a member first.")
            return
        member_id = self.members_tree.item(item[0])["values"][0]
        active = query("SELECT id FROM issues WHERE member_id=? AND status='Issued'", (member_id,))
        if active:
            messagebox.showerror("Members", "This member has an issued book.")
            return
        execute("DELETE FROM members WHERE id=?", (member_id,))
        self.refresh_all()

    def issue_book(self):
        if not self.book_combo.get() or not self.member_combo.get():
            messagebox.showwarning("Issue", "Select a book and member.")
            return

        book_id = int(self.book_combo.get().split(" - ", 1)[0])
        member_id = int(self.member_combo.get().split(" - ", 1)[0])

        book = query("SELECT available FROM books WHERE id=?", (book_id,))
        if not book or book[0]["available"] <= 0:
            messagebox.showerror("Issue", "No copies of this book are available.")
            return

        execute("""INSERT INTO issues(book_id, member_id, issue_date, status)
                   VALUES (?, ?, ?, 'Issued')""",
                (book_id, member_id, date.today().isoformat()))
        execute("UPDATE books SET available=available-1 WHERE id=?", (book_id,))
        messagebox.showinfo("Issue", "Book issued successfully.")
        self.refresh_all()

    def return_book(self):
        item = self.issues_tree.selection()
        if not item:
            messagebox.showwarning("Return", "Select an issued book.")
            return

        values = self.issues_tree.item(item[0])["values"]
        issue_id, status = values[0], values[5]
        if status != "Issued":
            messagebox.showinfo("Return", "This book has already been returned.")
            return

        issue = query("SELECT book_id FROM issues WHERE id=?", (issue_id,))
        if not issue:
            return

        execute("""UPDATE issues
                   SET return_date=?, status='Returned'
                   WHERE id=?""",
                (date.today().isoformat(), issue_id))
        execute("UPDATE books SET available=available+1 WHERE id=?", (issue[0]["book_id"],))
        messagebox.showinfo("Return", "Book returned successfully.")
        self.refresh_all()

    def refresh_all(self):
        for tree in [getattr(self, "books_tree", None), getattr(self, "members_tree", None), getattr(self, "issues_tree", None)]:
            if tree:
                for item in tree.get_children():
                    tree.delete(item)

        for row in query("SELECT * FROM books ORDER BY id DESC"):
            self.books_tree.insert("", "end", values=(
                row["id"], row["title"], row["author"], row["category"],
                row["isbn"], row["quantity"], row["available"]
            ))

        for row in query("SELECT * FROM members ORDER BY id DESC"):
            self.members_tree.insert("", "end", values=(
                row["id"], row["name"], row["phone"], row["email"]
            ))

        rows = query("""
            SELECT i.id, b.title AS book, m.name AS member,
                   i.issue_date, i.return_date, i.status
            FROM issues i
            JOIN books b ON b.id=i.book_id
            JOIN members m ON m.id=i.member_id
            ORDER BY i.id DESC
        """)
        for row in rows:
            self.issues_tree.insert("", "end", values=(
                row["id"], row["book"], row["member"],
                row["issue_date"], row["return_date"] or "", row["status"]
            ))

        books = query("SELECT id, title, author, available FROM books WHERE available > 0 ORDER BY title")
        members = query("SELECT id, name FROM members ORDER BY name")

        self.book_combo["values"] = [
            f'{r["id"]} - {r["title"]} by {r["author"]} ({r["available"]} available)'
            for r in books
        ]
        self.member_combo["values"] = [
            f'{r["id"]} - {r["name"]}' for r in members
        ]
        self.book_combo.set("")
        self.member_combo.set("")

if __name__ == "__main__":
    import database
    database.init_db()
    root = tk.Tk()
    root.withdraw()
    Dashboard(root, "admin")
    root.mainloop()
