# Medicine Information System
# A simple Flask website that searches medicines in SQL Server.
#
# Before running:
#   1. Install the packages:  pip install flask pyodbc
#   2. Change SERVER_NAME below to your SQL Server name.
#   3. Run this file:         python app.py
#   4. Open in your browser:  http://127.0.0.1:5000

from flask import Flask, render_template, request, abort, session, redirect, url_for
import pyodbc

app = Flask(__name__)
app.secret_key = "medicine-information-system-secret"

# Simple login for the class project (change these if you want)
USERNAME = "admin"
PASSWORD = "admin123"

# ---------------------------------------------------------------
# CHANGE THIS ONE LINE:
# Put your SQL Server name here. You can see it on the login
# screen of SQL Server Management Studio (SSMS).
# Example: r"localhost\SQLEXPRESS"
# ---------------------------------------------------------------
SERVER_NAME = r"localhost\SQLEXPRESS"
DATABASE = "MedicineDB"


def get_connection():
    """Connect to SQL Server using Windows login (no password needed)."""
    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER={SERVER_NAME};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(connection_string)


def get_categories():
    """Get all categories from the database (for the clickable chips)."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT CategoryID, CategoryName FROM Categories ORDER BY CategoryID")
    categories = [{"id": row.CategoryID, "name": row.CategoryName} for row in cursor.fetchall()]
    connection.close()
    return categories


def get_medicines(search_text, category_id=None):
    """Get medicines from the database.

    If search_text is empty, return all medicines.
    Otherwise, search by medicine name, brand name, or formula.
    """
    # This query joins the four tables together:
    # Medicines + BrandNames + Categories + SideEffects
    query = """
        SELECT
            m.MedicineID,
            m.MedicineName,
            m.Formula,
            m.Uses,
            b.BrandName,
            b.Manufacturer,
            b.PricePKR,
            c.CategoryName,
            s.SideEffect
        FROM Medicines m
        LEFT JOIN BrandNames b ON b.MedicineID = m.MedicineID
        LEFT JOIN Categories c ON c.CategoryID = m.CategoryID
        LEFT JOIN SideEffects s ON s.MedicineID = m.MedicineID
    """

    # If the user typed something in the search bar, filter the results.
    # The ? marks are placeholders: pyodbc fills them in safely,
    # so the search text can never break or change the query.
    conditions = []
    parameters = []
    if search_text:
        conditions.append("(m.MedicineName LIKE ? OR b.BrandName LIKE ? OR m.Formula LIKE ? OR c.CategoryName LIKE ?)")
        like_text = f"%{search_text}%"
        parameters += [like_text, like_text, like_text, like_text]
    if category_id:
        conditions.append("m.CategoryID = ?")
        parameters.append(category_id)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY m.MedicineName"

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, parameters)

    # Turn each database row into a simple dictionary for the HTML page.
    medicines = []
    for row in cursor.fetchall():
        medicines.append({
            "id": row.MedicineID,
            "medicine_name": row.MedicineName,
            "formula": row.Formula,
            "uses": row.Uses,
            "brand_name": row.BrandName,
            "manufacturer": row.Manufacturer,
            "price": row.PricePKR,
            "category": row.CategoryName,
            "side_effect": row.SideEffect,
        })

    connection.close()
    return medicines


def get_medicine(medicine_id):
    """Get one medicine by its ID, for its own detail page."""
    query = """
        SELECT m.MedicineID, m.MedicineName, m.Formula, m.Uses,
               b.BrandName, b.Manufacturer, b.PricePKR,
               c.CategoryName, s.SideEffect
        FROM Medicines m
        LEFT JOIN BrandNames b ON b.MedicineID = m.MedicineID
        LEFT JOIN Categories c ON c.CategoryID = m.CategoryID
        LEFT JOIN SideEffects s ON s.MedicineID = m.MedicineID
        WHERE m.MedicineID = ?
    """
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, (medicine_id,))
    row = cursor.fetchone()
    connection.close()
    if row is None:
        return None
    return {
        "id": row.MedicineID,
        "medicine_name": row.MedicineName,
        "formula": row.Formula,
        "uses": row.Uses,
        "brand_name": row.BrandName,
        "manufacturer": row.Manufacturer,
        "price": row.PricePKR,
        "category": row.CategoryName,
        "side_effect": row.SideEffect,
    }


@app.route("/login", methods=["GET", "POST"])
def login():
    """The login page. Username: admin, Password: admin123"""
    error = None
    if request.method == "POST":
        if request.form.get("username") == USERNAME and request.form.get("password") == PASSWORD:
            session["logged_in"] = True
            return redirect(url_for("home"))
        error = "Wrong username or password. Please try again."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def home():
    """The home page: search bar + list of medicines."""
    # Read the search text from the address bar, for example /?q=Panadol
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    search_text = request.args.get("q", "").strip()
    category_id = request.args.get("category", type=int)

    try:
        medicines = get_medicines(search_text, category_id)
        categories = get_categories()
        error = None
    except Exception:
        # If the database cannot be reached, show a friendly message
        # on the page instead of crashing.
        medicines = []
        categories = []
        error = (
            "Could not connect to the database. Please check that "
            "SQL Server is running and that SERVER_NAME in app.py "
            "matches your SQL Server name in SSMS."
        )

    return render_template(
        "index.html",
        medicines=medicines,
        categories=categories,
        selected_category=category_id,
        search_text=search_text,
        error=error,
    )


@app.route("/medicine/<int:medicine_id>")
def medicine_detail(medicine_id):
    """A separate page for one medicine, e.g. /medicine/1 for Panadol."""
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    try:
        medicine = get_medicine(medicine_id)
    except Exception:
        medicine = None
    if medicine is None:
        abort(404)
    return render_template("medicine.html", medicine=medicine)


if __name__ == "__main__":
    # debug=True shows helpful errors while you are developing.
    app.run(debug=True, port=5002)
