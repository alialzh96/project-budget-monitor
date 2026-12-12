import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import csv
from database import (
    fetch_all_projects,
    insert_project,
    update_project_spent,
    delete_project_by_id,
    add_expense_record,
    fetch_project_expenses,
)
SERVER_NAME = r"WIN-3VDFNGOKTOH\SQLEXPRESS"
DATABASE_NAME = "ProjectMonitorDB"


def get_connection():
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={SERVER_NAME};"
        f"DATABASE={DATABASE_NAME};"
        "Trusted_Connection=yes;"
    )
    return pyodbc.connect(conn_str)

def get_selected_project():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("No Selection", "Please select a project from the table first.")
        return None
    values = tree.item(selected[0], "values")
    return {
        "id": int(values[0]),
        "name": values[1],
        "initial_budget": float(values[2]),
        "spent": float(values[3]),
        "status": values[5],
    }

def view_expenses_gui():
    proj = get_selected_project()
    if not proj:
        return

    try:
        expenses = fetch_project_expenses(proj["id"])
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
        return

    win = tk.Toplevel(root)
    win.title(f"Expenses - {proj['name']}")
    win.geometry("620x300")

    cols = ("Expense ID", "Description", "Amount", "Date")
    exp_tree = ttk.Treeview(win, columns=cols, show="headings")
    for col in cols:
        exp_tree.heading(col, text=col)
        exp_tree.column(col, anchor=tk.CENTER, width=140)

    for exp in expenses:
        exp_tree.insert(
            "",
            tk.END,
            values=(exp.ExpenseId, exp.Description, f"{exp.Amount:.2f}", str(exp.ExpenseDate)),
        )

    exp_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

def update_spent_gui():
    proj = get_selected_project()
    if not proj:
        return

    new_spent = simpledialog.askfloat(
        "Update Spent Amount",
        f"Project: {proj['name']}\nInitial Budget: {proj['initial_budget']:.2f}\nCurrent Spent: {proj['spent']:.2f}\n\nEnter new spent amount:",
        minvalue=0.0,
    )
    if new_spent is None:
        return

    budget = proj["initial_budget"]
    if new_spent > budget:
        new_status = "Over budget!"
    elif budget > 0 and (new_spent / budget) >= 0.8:
        new_status = "Warning! Budget is getting low."
    else:
        new_status = "Healthy and stable."

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE Projects SET SpentAmount = ?, Status = ? WHERE Id = ?",
            (new_spent, new_status, proj["id"]),
        )
        conn.commit()
        conn.close()
        load_projects()
        messagebox.showinfo("Updated", f"Spent amount updated for '{proj['name']}'.")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))


def delete_project_gui():
    proj = get_selected_project()
    if not proj:
        return

    confirm = messagebox.askyesno(
        "Confirm Deletion",
        f"Are you sure you want to delete '{proj['name']}' (ID: {proj['id']})?",
    )
    if not confirm:
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Projects WHERE Id = ?", (proj["id"],))
        conn.commit()
        conn.close()
        load_projects()
        messagebox.showinfo("Deleted", f"Project '{proj['name']}' deleted.")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))


def export_csv_gui():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT Id, ProjectName, InitialBudget, SpentAmount, "
            "(InitialBudget - SpentAmount) AS Remaining, Status FROM Projects"
        )
        rows = cursor.fetchall()
        conn.close()

        with open("projects_report.csv", mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Project Name", "Initial Budget", "Spent Amount", "Remaining", "Status"])
            for r in rows:
                writer.writerow([r.Id, r.ProjectName, r.InitialBudget, r.SpentAmount, r.Remaining, r.Status])

        messagebox.showinfo("Exported", "Report exported to projects_report.csv successfully!")
    except Exception as e:
        messagebox.showerror("Export Error", str(e))

def load_projects():
    for item in tree.get_children():
        tree.delete(item)

    try:
        rows = fetch_all_projects()
        for row in rows:
            tree.insert(
                "",
                tk.END,
                values=(
                    row.Id,
                    row.ProjectName,
                    f"{row.InitialBudget:.2f}",
                    f"{row.SpentAmount:.2f}",
                    f"{row.Remaining:.2f}",
                    row.Status,
                ),
            )
    except Exception as e:
        messagebox.showerror("Database Error", str(e))


def add_project():
    name = name_entry.get().strip()
    budget_text = budget_entry.get().strip()
    spent_text = spent_entry.get().strip()

    if not name:
        messagebox.showwarning("Input Required", "Please enter a project name.")
        return

    try:
        initial_budget = float(budget_text)
        spent_amount = float(spent_text)
    except ValueError:
        messagebox.showerror("Invalid Input", "Initial budget and spent amount must be valid numbers.")
        return

    if initial_budget < 0 or spent_amount < 0:
        messagebox.showerror("Invalid Input", "Amounts cannot be negative.")
        return

    try:
        insert_project(name, initial_budget, spent_amount)
        name_entry.delete(0, tk.END)
        budget_entry.delete(0, tk.END)
        spent_entry.delete(0, tk.END)
        load_projects()
        messagebox.showinfo("Success", f"Project '{name}' added successfully!")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))


def get_selected_project():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("No Selection", "Please select a project from the table first.")
        return None
    values = tree.item(selected[0], "values")
    return {
        "id": int(values[0]),
        "name": values[1],
        "initial_budget": float(values[2]),
        "spent": float(values[3]),
        "status": values[5],
    }


def update_spent_gui():
    proj = get_selected_project()
    if not proj:
        return

    new_spent = simpledialog.askfloat(
        "Update Spent Amount",
        f"Project: {proj['name']}\nInitial Budget: {proj['initial_budget']:.2f}\nCurrent Spent: {proj['spent']:.2f}\n\nEnter new spent amount:",
        minvalue=0.0,
    )
    if new_spent is None:
        return

    try:
        update_project_spent(proj["id"], proj["initial_budget"], new_spent)
        load_projects()
        messagebox.showinfo("Updated", f"Spent amount updated for '{proj['name']}'.")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))


def delete_project_gui():
    proj = get_selected_project()
    if not proj:
        return

    confirm = messagebox.askyesno(
        "Confirm Deletion",
        f"Are you sure you want to delete '{proj['name']}' (ID: {proj['id']})?",
    )
    if not confirm:
        return

    try:
        delete_project_by_id(proj["id"])
        load_projects()
        messagebox.showinfo("Deleted", f"Project '{proj['name']}' deleted.")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))


def export_csv_gui():
    try:
        rows = fetch_all_projects()
        with open("projects_report.csv", mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Project Name", "Initial Budget", "Spent Amount", "Remaining", "Status"])
            for r in rows:
                writer.writerow([r.Id, r.ProjectName, r.InitialBudget, r.SpentAmount, r.Remaining, r.Status])

        messagebox.showinfo("Exported", "Report exported to projects_report.csv successfully!")
    except Exception as e:
        messagebox.showerror("Export Error", str(e))

root = tk.Tk()
root.title("Project Monitor System")
root.geometry("820x420")

title_label = tk.Label(root, text="Project Budget & Status Monitor", font=("Arial", 16, "bold"))
title_label.pack(pady=10)

columns = ("ID", "Project Name", "Initial Budget", "Spent Amount", "Remaining", "Status")
tree = ttk.Treeview(root, columns=columns, show="headings", height=12)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=130, anchor="center")

tree.column("Status", width=180)
tree.pack(padx=15, pady=10, fill="both", expand=True)

refresh_btn = tk.Button(root, text="Refresh Projects", command=load_projects, font=("Arial", 11))
refresh_btn.pack(pady=8)
def add_expense_gui():
    proj = get_selected_project()
    if not proj:
        return

    description = simpledialog.askstring(
        "Expense Description",
        f"Project: {proj['name']}\nEnter expense description:",
    )
    if description is None or not description.strip():
        return

    amount = simpledialog.askfloat(
        "Expense Amount",
        f"Project: {proj['name']}\nEnter expense amount:",
        minvalue=0.01,
    )
    if amount is None:
        return

    try:
        add_expense_record(proj["id"], description.strip(), amount)
        load_projects()
        messagebox.showinfo("Expense Added", f"Expense recorded for '{proj['name']}'.")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))

def add_project():
    name = name_entry.get().strip()
    budget_text = budget_entry.get().strip()
    spent_text = spent_entry.get().strip()

    if not name:
        messagebox.showwarning("Input Required", "Please enter a project name.")
        return

    try:
        initial_budget = float(budget_text)
        spent_amount = float(spent_text)
    except ValueError:
        messagebox.showerror("Invalid Input", "Initial budget and spent amount must be valid numbers.")
        return

    if initial_budget < 0 or spent_amount < 0:
        messagebox.showerror("Invalid Input", "Amounts cannot be negative.")
        return

    if spent_amount > initial_budget:
        status = "Over budget!"
    elif initial_budget > 0 and (spent_amount / initial_budget) >= 0.8:
        status = "Warning! Budget is getting low."
    else:
        status = "Healthy and stable."

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Projects (ProjectName, InitialBudget, SpentAmount, Status) VALUES (?, ?, ?, ?)",
            (name, initial_budget, spent_amount, status),
        )
        conn.commit()
        conn.close()

        name_entry.delete(0, tk.END)
        budget_entry.delete(0, tk.END)
        spent_entry.delete(0, tk.END)

        load_projects()
        messagebox.showinfo("Success", f"Project '{name}' added successfully!")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
root = tk.Tk()
root.title("Project Monitor System")
root.geometry("860x480")

title_label = tk.Label(root, text="Project Budget & Status Monitor", font=("Arial", 16, "bold"))
title_label.pack(pady=10)

form_frame = tk.Frame(root)
form_frame.pack(pady=5)

tk.Label(form_frame, text="Project Name:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=4)
name_entry = tk.Entry(form_frame, width=20, font=("Arial", 10))
name_entry.grid(row=0, column=1, padx=5, pady=4)

tk.Label(form_frame, text="Initial Budget:", font=("Arial", 10)).grid(row=0, column=2, padx=5, pady=4)
budget_entry = tk.Entry(form_frame, width=15, font=("Arial", 10))
budget_entry.grid(row=0, column=3, padx=5, pady=4)

tk.Label(form_frame, text="Spent Amount:", font=("Arial", 10)).grid(row=0, column=4, padx=5, pady=4)
spent_entry = tk.Entry(form_frame, width=15, font=("Arial", 10))
spent_entry.grid(row=0, column=5, padx=5, pady=4)

add_btn = tk.Button(
    form_frame,
    text="Add Project",
    command=add_project,
    font=("Arial", 10, "bold"),
)
add_btn.grid(row=0, column=6, padx=10, pady=4)

columns = ("ID", "Project Name", "Initial Budget", "Spent Amount", "Remaining", "Status")
tree = ttk.Treeview(root, columns=columns, show="headings", height=12)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=130, anchor="center")

tree.column("Status", width=190)
tree.pack(padx=15, pady=10, fill="both", expand=True)

btn_frame = tk.Frame(root)
btn_frame.pack(pady=8)

tk.Button(btn_frame, text="Refresh Projects", command=load_projects, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
tk.Button(btn_frame, text="Update Spent", command=update_spent_gui, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
tk.Button(btn_frame, text="Delete Project", command=delete_project_gui, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
tk.Button(btn_frame, text="Export CSV", command=export_csv_gui, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
tk.Button(btn_frame, text="Add Expense", command=add_expense_gui, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
tk.Button(btn_frame, text="View Expenses", command=view_expenses_gui, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

load_projects()
root.mainloop()
