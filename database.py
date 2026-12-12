import pyodbc
from config import SERVER_NAME, DATABASE_NAME, DRIVER_NAME

def get_connection():
    conn_str = (
        f"DRIVER={{{DRIVER_NAME}}};"
        f"SERVER={SERVER_NAME};"
        f"DATABASE={DATABASE_NAME};"
        "Trusted_Connection=yes;"
    )
    return pyodbc.connect(conn_str)


def calculate_status(initial_budget: float, spent_amount: float) -> str:
    if spent_amount > initial_budget:
        return "Over budget!"
    elif initial_budget > 0 and (spent_amount / initial_budget) >= 0.8:
        return "Warning! Budget is getting low."
    return "Healthy and stable."


def fetch_all_projects():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT Id, ProjectName, InitialBudget, SpentAmount, "
        "(InitialBudget - SpentAmount) AS Remaining, Status FROM Projects"
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def insert_project(name: str, initial_budget: float, spent_amount: float):
    status = calculate_status(initial_budget, spent_amount)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Projects (ProjectName, InitialBudget, SpentAmount, Status) VALUES (?, ?, ?, ?)",
        (name, initial_budget, spent_amount, status),
    )
    conn.commit()
    conn.close()


def update_project_spent(project_id: int, initial_budget: float, new_spent: float):
    new_status = calculate_status(initial_budget, new_spent)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE Projects SET SpentAmount = ?, Status = ? WHERE Id = ?",
        (new_spent, new_status, project_id),
    )
    conn.commit()
    conn.close()


def delete_project_by_id(project_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Projects WHERE Id = ?", (project_id,))
    conn.commit()
    conn.close()
def add_expense_record(project_id: int, description: str, amount: float):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO Expenses (ProjectId, Description, Amount) VALUES (?, ?, ?)",
        (project_id, description, amount),
    )

    cursor.execute(
        "SELECT COALESCE(SUM(Amount), 0) FROM Expenses WHERE ProjectId = ?",
        (project_id,),
    )
    total_spent = float(cursor.fetchone()[0])

    cursor.execute("SELECT InitialBudget FROM Projects WHERE Id = ?", (project_id,))
    row = cursor.fetchone()
    if row is None:
        conn.rollback()
        conn.close()
        raise ValueError("Project not found.")

    initial_budget = float(row.InitialBudget)
    new_status = calculate_status(initial_budget, total_spent)

    cursor.execute(
        "UPDATE Projects SET SpentAmount = ?, Status = ? WHERE Id = ?",
        (total_spent, new_status, project_id),
    )

    conn.commit()
    conn.close()

def fetch_project_expenses(project_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT ExpenseId, Description, Amount, ExpenseDate "
        "FROM Expenses WHERE ProjectId = ? ORDER BY ExpenseDate DESC",
        (project_id,),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows