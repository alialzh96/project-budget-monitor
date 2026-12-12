import pyodbc

conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=WIN-3VDFNGOKTOH\\SQLEXPRESS;"
    "DATABASE=ProjectMonitorDB;"
    "Trusted_Connection=yes;"
)

conn = pyodbc.connect(conn_str)
cursor = conn.cursor()

cursor.execute("SELECT Id, ProjectName, InitialBudget, SpentAmount, Status FROM Projects")
rows = cursor.fetchall()

for row in rows:
    print(f"ID: {row.Id} | Project: {row.ProjectName} | Spent: {row.SpentAmount} | Status: {row.Status}")

conn.close()