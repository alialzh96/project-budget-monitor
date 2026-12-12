import pyodbc
import csv
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=WIN-3VDFNGOKTOH\\SQLEXPRESS;"
    "DATABASE=ProjectMonitorDB;"
    "Trusted_Connection=yes;"
)


def get_connection():
    return pyodbc.connect(conn_str)


def calculate_status(initial_budget, spent_amount):
    remaining = initial_budget - spent_amount
    if remaining < 0:
        return "Over budget!"
    elif remaining <= initial_budget * 0.2:
        return "Warning! Budget is getting low."
    else:
        return "Healthy and stable."


def view_projects():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT Id, ProjectName, InitialBudget, SpentAmount, Status FROM Projects ORDER BY Id")
    rows = cursor.fetchall()
    print("\n--- Projects List ---")
    for row in rows:
        remaining = float(row.InitialBudget) - float(row.SpentAmount)
        print(
            f"ID: {row.Id} | Name: {row.ProjectName} | "
            f"Budget: {row.InitialBudget} | Spent: {row.SpentAmount} | "
            f"Remaining: {remaining:.2f} | Status: {row.Status}"
        )
    conn.close()
def get_float_input(prompt):
    while True:
        try:
            return float(input(prompt).strip())
        except ValueError:
            print("Invalid number! Please enter digits only (e.g. 5000 or 2500.50).")

def filter_by_status():
    print("\nSelect status to filter:")
    print("1. Healthy and stable.")
    print("2. Warning! Budget is getting low.")
    print("3. Over budget!")

    status_choice = input("Choose status (1-3): ").strip()
    status_map = {
        "1": "Healthy and stable.",
        "2": "Warning! Budget is getting low.",
        "3": "Over budget!",
    }

    selected_status = status_map.get(status_choice)
    if not selected_status:
        print("Invalid status choice.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT Id, ProjectName, InitialBudget, SpentAmount, Status
        FROM Projects
        WHERE Status = ?
        ORDER BY Id
        """,
        (selected_status,),
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print(f"No projects with status: '{selected_status}'")
        return

    print(f"\n--- Projects ({selected_status}) ---")
    for row in rows:
        remaining = float(row.InitialBudget) - float(row.SpentAmount)
        print(
            f"ID: {row.Id} | Name: {row.ProjectName} | "
            f"Budget: {row.InitialBudget} | Spent: {row.SpentAmount} | "
            f"Remaining: {remaining:.2f}"
        )


def add_project():
    name = input("Enter project name: ").strip()
    budget = get_float_input("Enter initial budget: ")
    spent = get_float_input("Enter spent amount: ")
    status = calculate_status(budget, spent)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Projects (ProjectName, InitialBudget, SpentAmount, Status) VALUES (?, ?, ?, ?)",
        (name, budget, spent, status),
    )
    conn.commit()
    conn.close()
    print("Project added successfully!")


def update_spent():
    name = input("Enter project name to update: ").strip()
    new_spent = get_float_input("Enter new spent amount: ")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT InitialBudget FROM Projects WHERE ProjectName = ?", (name,))
    row = cursor.fetchone()

    if row is None:
        print("Project not found!")
    else:
        budget = float(row.InitialBudget)
        status = calculate_status(budget, new_spent)
        cursor.execute(
            "UPDATE Projects SET SpentAmount = ?, Status = ? WHERE ProjectName = ?",
            (new_spent, status, name),
        )
        conn.commit()
        print(f"Updated '{name}' successfully! Status: {status}")
    conn.close()


def delete_project():
    name = input("Enter project name to delete: ").strip()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT Id, ProjectName, InitialBudget, SpentAmount, Status FROM Projects WHERE ProjectName = ?",
        (name,),
    )
    row = cursor.fetchone()

    if row is None:
        print("Project not found!")
        conn.close()
        return

    print(
        f"Found -> ID: {row.Id} | Name: {row.ProjectName} | "
        f"Budget: {row.InitialBudget} | Spent: {row.SpentAmount} | Status: {row.Status}"
    )
    confirm = input("Are you sure you want to delete this project? (y/n): ").strip().lower()

    if confirm == "y":
        cursor.execute("DELETE FROM Projects WHERE ProjectName = ?", (name,))
        conn.commit()
        print("Project deleted successfully!")
    else:
        print("Deletion cancelled.")

    conn.close()
def show_summary():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT
            COUNT(*) AS TotalProjects,
            ISNULL(SUM(InitialBudget), 0) AS TotalBudget,
            ISNULL(SUM(SpentAmount), 0) AS TotalSpent
        FROM Projects
        """
    )
    row = cursor.fetchone()
    conn.close()

    total_budget = float(row.TotalBudget)
    total_spent = float(row.TotalSpent)
    total_remaining = total_budget - total_spent

    print("\n--- Projects Summary ---")
    print(f"Total Projects  : {row.TotalProjects}")
    print(f"Total Budget    : {total_budget:.2f}")
    print(f"Total Spent     : {total_spent:.2f}")
    print(f"Total Remaining : {total_remaining:.2f}")
def search_project():
    keyword = input("Enter project name or part of it: ").strip()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT Id, ProjectName, InitialBudget, SpentAmount, Status
        FROM Projects
        WHERE ProjectName LIKE ?
        ORDER BY Id
        """,
        (f"%{keyword}%",),
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print(f"No projects matching '{keyword}'.")
        return

    print(f"\n--- Search Results for '{keyword}' ---")
    for row in rows:
        remaining = float(row.InitialBudget) - float(row.SpentAmount)
        print(
            f"ID: {row.Id} | Name: {row.ProjectName} | "
            f"Budget: {row.InitialBudget} | Spent: {row.SpentAmount} | "
            f"Remaining: {remaining:.2f} | Status: {row.Status}"
        )
def export_to_csv():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT Id, ProjectName, InitialBudget, SpentAmount, Status
        FROM Projects
        ORDER BY Id
        """
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No projects to export.")
        return

    filename = "projects_report.csv"
    with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Project Name", "Initial Budget", "Spent Amount", "Remaining", "Status"])

        for row in rows:
            budget = float(row.InitialBudget)
            spent = float(row.SpentAmount)
            remaining = budget - spent
            writer.writerow([row.Id, row.ProjectName, f"{budget:.2f}", f"{spent:.2f}", f"{remaining:.2f}", row.Status])

    print(f"Exported {len(rows)} projects to '{filename}' successfully!")

def update_initial_budget():
    name = input("Enter project name to update budget: ").strip()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT Id, ProjectName, InitialBudget, SpentAmount, Status FROM Projects WHERE ProjectName = ?",
        (name,),
    )
    row = cursor.fetchone()

    if row is None:
        print("Project not found!")
        conn.close()
        return

    print(
        f"Current -> ID: {row.Id} | Name: {row.ProjectName} | "
        f"Initial Budget: {row.InitialBudget} | Spent: {row.SpentAmount} | Status: {row.Status}"
    )

    new_budget = get_float_input("Enter new initial budget: ")
    spent = float(row.SpentAmount)

    if spent > new_budget:
        new_status = "Over budget!"
    elif new_budget > 0 and (spent / new_budget) >= 0.8:
        new_status = "Warning! Budget is getting low."
    else:
        new_status = "Healthy and stable."

    cursor.execute(
        "UPDATE Projects SET InitialBudget = ?, Status = ? WHERE ProjectName = ?",
        (new_budget, new_status, name),
    )
    conn.commit()
    conn.close()

    print("Initial budget and status updated successfully!")

while True:
    print("\n=== Project Monitor Menu ===")
    print("1. View all projects")
    print("2. Add a project")
    print("3. Update spent amount")
    print("4. Delete a project")
    print("5. View summary")
    print("6. Exit")
    print("7. Search project by name")
    print("8. Filter by status")
    print("9. Export to csv")
    print("10. Update initial budget")

    choice = input("Choose an option (1-8): ").strip()

    if choice == "1":
        view_projects()
    elif choice == "2":
        add_project()
    elif choice == "3":
        update_spent()
    elif choice == "4":
        delete_project()
    elif choice == "5":
        show_summary()
    elif choice == "6":
        print("Goodbye!")
        break
    elif choice == "7":
        search_project()
    elif choice == "8":
        filter_by_status()
    elif choice == "9":
        export_to_csv()
    elif choice == "10":
        update_initial_budget()
    else:
        print("Invalid choice, try again.")