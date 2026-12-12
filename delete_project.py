import pyodbc

conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=WIN-3VDFNGOKTOH\\SQLEXPRESS;"
    "DATABASE=ProjectMonitorDB;"
    "Trusted_Connection=yes;"
)

project_name = input("Enter project name to delete: ").strip()

conn = pyodbc.connect(conn_str)
cursor = conn.cursor()

cursor.execute("DELETE FROM Projects WHERE ProjectName = ?", (project_name,))
deleted_count = cursor.rowcount
conn.commit()

if deleted_count == 0:
    print(f"No project found with name '{project_name}'.")
else:
    print(f"Deleted '{project_name}' successfully!")

conn.close()