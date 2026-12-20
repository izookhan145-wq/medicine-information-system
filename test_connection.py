# Simple test: can Python connect to the MedicineDB database?
import pyodbc

connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    r"SERVER=localhost\SQLEXPRESS;"
    "DATABASE=MedicineDB;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

connection = pyodbc.connect(connection_string)
cursor = connection.cursor()
cursor.execute("SELECT COUNT(*) FROM Medicines")
count = cursor.fetchone()[0]
print(f"Connected! Medicines in database: {count}")
connection.close()
