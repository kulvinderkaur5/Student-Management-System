
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

# ======================== DATABASE CONNECTION ========================
conn = sqlite3.connect('students.db')
cursor = conn.cursor()
cursor.execute('''
CREATE TABLE IF NOT EXISTS students (
    roll_no INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    course TEXT NOT NULL,
    marks INTEGER NOT NULL
)
''')
conn.commit()

# ======================== MAIN STUDENT MANAGEMENT WINDOW ========================
def open_main_window():
    login_window.destroy()  # Close login page

    root = tk.Tk()
    root.title("🎓 Student Management System")
    root.geometry("950x680")
    root.configure(bg="#EAF2F8")

    # ----- Header -----
    header = tk.Canvas(root, width=950, height=80, highlightthickness=0)
    header.pack(fill="x")
    header.create_rectangle(0, 0, 950, 80, fill="#1F618D", outline="")
    header.create_text(475, 40, text="🎓 STUDENT MANAGEMENT SYSTEM",
                       fill="white", font=("Helvetica", 22, "bold"))

    # ----- Input Frame -----
    form_frame = tk.Frame(root, bg="white", bd=1, relief="solid")
    form_frame.place(x=50, y=100, width=850, height=190)
    tk.Label(form_frame, text="🧾 Student Details", bg="white", fg="#2C3E50",
             font=("Arial", 13, "bold")).place(x=20, y=10)

    labels = ["Roll No:", "Name:", "Course:", "Marks:"]
    entries = []
    for i, label in enumerate(labels):
        tk.Label(form_frame, text=label, bg="white", font=("Arial", 11, "bold"), fg="#34495E").place(x=50, y=50 + i*30)
        entry = tk.Entry(form_frame, font=("Arial", 11), width=30, bd=1, relief="solid")
        entry.place(x=180, y=50 + i*30)
        entries.append(entry)

    roll_entry, name_entry, course_entry, marks_entry = entries

    # ----- FUNCTIONS -----
    def clear_entries():
        roll_entry.delete(0, tk.END)
        name_entry.delete(0, tk.END)
        course_entry.delete(0, tk.END)
        marks_entry.delete(0, tk.END)

    def add_student():
        roll = roll_entry.get()
        name = name_entry.get()
        course = course_entry.get()
        marks = marks_entry.get()
        if not (roll and name and course and marks):
            messagebox.showwarning("⚠️ Warning", "Please fill all fields!")
            return
        try:
            cursor.execute("INSERT INTO students VALUES (?, ?, ?, ?)", 
                        (int(roll), name, course, int(marks)))
            conn.commit()
            messagebox.showinfo("✅ Success", "Student added successfully!")
            clear_entries()
            view_students()
        except sqlite3.IntegrityError:
            messagebox.showerror("❌ Error", "Roll Number already exists!")

    def view_students():
        for row in tree.get_children():
            tree.delete(row)
        cursor.execute("SELECT * FROM students")
        rows = cursor.fetchall()
        for i, row in enumerate(rows):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            tree.insert('', 'end', values=row, tags=(tag,))

    def update_student():
        roll = roll_entry.get()
        marks = marks_entry.get()
        if not (roll and marks):
            messagebox.showwarning("⚠️ Warning", "Enter Roll No and new Marks!")
            return
        cursor.execute("UPDATE students SET marks = ? WHERE roll_no = ?", (int(marks), int(roll)))
        conn.commit()
        messagebox.showinfo("✏️ Updated", "Record updated successfully!")
        clear_entries()
        view_students()

    def delete_student():
        roll = roll_entry.get()
        if not roll:
            messagebox.showwarning("⚠️ Warning", "Enter Roll No to delete!")
            return
        cursor.execute("DELETE FROM students WHERE roll_no = ?", (int(roll),))
        conn.commit()
        messagebox.showinfo("🗑️ Deleted", "Record deleted successfully!")
        clear_entries()
        view_students()

    def search_student():
        roll = roll_entry.get()
        if not roll:
            messagebox.showwarning("⚠️ Warning", "Enter Roll No to search!")
            return
        cursor.execute("SELECT * FROM students WHERE roll_no = ?", (int(roll),))
        result = cursor.fetchone()
        if result:
            messagebox.showinfo("🎓 Student Found", 
                                f"Roll No: {result[0]}\nName: {result[1]}\nCourse: {result[2]}\nMarks: {result[3]}")
        else:
            messagebox.showerror("Not Found", "No record found!")

    # ----- Buttons Frame -----
    button_frame = tk.Frame(root, bg="#EAF2F8")
    button_frame.place(x=80, y=310)

    def styled_button(text, command, bg, fg):
        btn = tk.Button(button_frame, text=text, command=command,
                        bg=bg, fg=fg, font=("Arial", 10, "bold"),
                        width=15, relief="flat", pady=8, cursor="hand2", bd=0)
        btn.bind("<Enter>", lambda e: btn.config(bg="#1A5276"))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))
        return btn

    buttons = [
        ("➕ Add", add_student, "#2ECC71", "white"),
        ("📋 View All", view_students, "#3498DB", "white"),
        ("✏️ Update", update_student, "#F1C40F", "black"),
        ("🗑️ Delete", delete_student, "#E74C3C", "white"),
        ("🔍 Search", search_student, "#9B59B6", "white"),
        ("🧹 Clear", clear_entries, "#34495E", "white")
    ]

    for i, (text, cmd, bg, fg) in enumerate(buttons):
        styled_button(text, cmd, bg, fg).grid(row=0, column=i, padx=10, pady=10)

    # ----- Table Frame -----
    table_frame = tk.Frame(root, bg="white", bd=1, relief="solid")
    table_frame.place(x=50, y=370, width=850, height=240)

    columns = ("Roll No", "Name", "Course", "Marks")
    tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=10)
    tree.pack(fill="both", expand=True)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=200)

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview.Heading", font=("Arial", 11, "bold"), background="#2471A3", foreground="white")
    style.configure("Treeview", font=("Arial", 10), rowheight=28, background="#FDFEFE", fieldbackground="#FDFEFE")
    tree.tag_configure('evenrow', background="#EBF5FB")
    tree.tag_configure('oddrow', background="#FFFFFF")

    footer = tk.Label(root, text="© 2025 Student Management System | Built with Python + SQLite", 
                    font=("Arial", 9), bg="#1F618D", fg="white", pady=8)
    footer.pack(fill="x", side="bottom")

    view_students()
    root.mainloop()

# ======================== LOGIN WINDOW (IMPROVED) ========================
def verify_login():
    user = username_entry.get()
    pwd = password_entry.get()
    if user == "admin" and pwd == "1234":
        messagebox.showinfo("✅ Login Success", "Welcome, Admin!")
        open_main_window()
    else:
        messagebox.showerror("❌ Access Denied", "Invalid username or password!")

login_window = tk.Tk()
login_window.title("🔐 Login - Student Management System")
login_window.geometry("500x450")
login_window.configure(bg="#2980B9")  # Blue gradient look

# ----- Login Card -----
login_card = tk.Frame(login_window, bg="white", bd=0, relief="flat")
login_card.place(relx=0.5, rely=0.5, anchor="center", width=380, height=300)

tk.Label(login_card, text="🔐 Login", font=("Helvetica", 24, "bold"), fg="#2C3E50", bg="white").pack(pady=20)

# Placeholder function
def on_entry_click(event, placeholder):
    if event.widget.get() == placeholder:
        event.widget.delete(0, "end")
        event.widget.config(fg='black')

def on_focusout(event, placeholder):
    if event.widget.get() == '':
        event.widget.insert(0, placeholder)
        event.widget.config(fg='grey')
        
# Username Entry
username_entry = tk.Entry(login_card, font=("Arial", 12), width=28, bd=0, bg="#F0F3F4", fg="grey")
username_entry.pack(pady=10, ipady=6)
username_placeholder = "Username"
username_entry.insert(0, username_placeholder)
username_entry.bind('<FocusIn>', lambda e: on_entry_click(e, username_placeholder))
username_entry.bind('<FocusOut>', lambda e: on_focusout(e, username_placeholder))

# Password Entry
password_entry = tk.Entry(login_card, font=("Arial", 12), width=28, bd=0, bg="#F0F3F4", fg="grey", show="")
password_entry.pack(pady=10, ipady=6)
password_placeholder = "Password"
password_entry.insert(0, password_placeholder)
password_entry.bind('<FocusIn>', lambda e: on_entry_click(e, password_placeholder))
password_entry.bind('<FocusOut>', lambda e: on_focusout(e, password_placeholder))

# Show/Hide password
def toggle_password():
    if password_entry.cget("show") == "":
        password_entry.config(show="•")
    else:
        password_entry.config(show="")

show_pwd_btn = tk.Button(login_card, text="👁️", command=toggle_password, bd=0, bg="white", cursor="hand2")
show_pwd_btn.place(x=330, y=143)

# Login Button
login_btn = tk.Button(login_card, text="LOGIN", font=("Arial", 12, "bold"), bg="#27AE60", fg="white",
                      width=25, pady=8, command=verify_login, cursor="hand2", relief="flat")
login_btn.pack(pady=20)

# Footer
footer_label = tk.Label(login_window, text="© 2025 Student Management System", font=("Arial", 9),
                        bg="#2980B9", fg="white")
footer_label.pack(fill="x", side="bottom")

login_window.mainloop()