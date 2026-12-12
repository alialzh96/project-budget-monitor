import pyodbc

conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=WIN-3VDFNGOKTOH\\SQLEXPRESS;"
    "DATABASE=ProjectMonitorDB;"
    "Trusted_Connection=yes;"
)

project_name = input("Enter project name to update: ").strip()
new_spent = float(input("Enter new spent amount: "))

conn = pyodbc.connect(conn_str)
cursor = conn.cursor()

# نجلب الميزانية الأولية للمشروع أولاً لنحسب الحالة الجديدة بدقة
cursor.execute("SELECT InitialBudget FROM Projects WHERE ProjectName = ?", (project_name,))
row = cursor.fetchone()

if row is None:
    print("Project not found!")
else:
    initial_budget = float(row.InitialBudget)
    remaining = initial_budget - new_spent

    if remaining < 0:
        new_status = "Over budget!"
    elif remaining <= initial_budget * 0.2:
        new_status = "Warning! Budget is getting low."
    else:
        new_status = "Healthy and stable."

    update_query = """
    UPDATE Projects
    SET SpentAmount = ?, Status = ?
    WHERE ProjectName = ?
    """
    cursor.execute(update_query, (new_spent, new_status, project_name))
    conn.commit()
    print(f"Updated '{project_name}' successfully! New status: {new_status}")

conn.close()