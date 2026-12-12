import pyodbc

conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=WIN-3VDFNGOKTOH\\SQLEXPRESS;"
    "DATABASE=ProjectMonitorDB;"
    "Trusted_Connection=yes;"
)

project_name = input("Enter project name: ").strip()
initial_budget = float(input("Enter initial budget: "))
spent_amount = float(input("Enter spent amount: "))

remaining = initial_budget - spent_amount
if remaining < 0:
    status = "Over budget!"
elif remaining <= initial_budget * 0.2:
    status = "Warning! Budget is getting low."
else:
    status = "Healthy and stable."

conn = pyodbc.connect(conn_str)
cursor = conn.cursor()

query = """
INSERT INTO Projects (ProjectName, InitialBudget, SpentAmount, Status)
VALUES (?, ?, ?, ?)
"""

cursor.execute(query, (project_name, initial_budget, spent_amount, status))
conn.commit()

print("Saved to SQL Server successfully!")
conn.close()