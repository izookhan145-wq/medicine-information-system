# Medicine Information System

A simple website for searching medicines. You can search by **brand name**,
**medicine name**, or **formula**, and see each medicine's category,
manufacturer, price, uses, and side effects.

- **Frontend:** HTML and CSS (no frameworks)
- **Backend:** Python with Flask
- **Database:** Microsoft SQL Server (`MedicineDB`), connected with pyodbc

## How to run it (step by step)

### 1. Install Python
Download Python from [python.org](https://www.python.org/downloads/) and run
the installer. **Important:** tick **"Add python.exe to PATH"** on the first
installer screen, then click **Install Now**.

Check it worked by opening a terminal and typing:

```
python --version
```

### 2. Install Flask and pyodbc
In VS Code, open the terminal (**Terminal → New Terminal**) and run:

```
pip install flask pyodbc
```

(Or install everything from the list file: `pip install -r requirements.txt`)

### 3. Install the ODBC driver
Download **Microsoft ODBC Driver 18 for SQL Server (x64)** from Microsoft's
website and install it. This is what lets Python talk to SQL Server.

### 4. Set your server name
Open `app.py` and change this one line near the top to your SQL Server name
(you can see it on the SSMS login screen):

```python
SERVER_NAME = r"localhost\SQLEXPRESS"
```

### 5. Run the website
In the VS Code terminal, inside this project folder, run:

```
python app.py
```

Then open your browser and go to:

```
http://127.0.0.1:5000
```

To stop the website, press **Ctrl + C** in the terminal.

## Project structure

```
medicine-information-system/
├── app.py               <- Python backend (Flask + database connection)
├── templates/
│   └── index.html       <- The web page (search bar + medicine cards)
├── static/
│   └── style.css        <- Colours and layout for the page
├── requirements.txt     <- List of Python packages to install
├── preview.html         <- Standalone preview (open it in a browser, no server needed)
└── README.md            <- This file
```

## How it works (for presenting in class)

1. The user types in the search bar and clicks **Search**.
2. Flask (`app.py`) receives the search text.
3. Python sends one SQL query to SQL Server. The query joins the
   `Medicines`, `BrandNames`, `Categories`, and `SideEffects` tables and
   matches the search text against medicine name, brand name, or formula.
4. Flask puts the results into `templates/index.html`, and the browser
   shows one card per medicine.

## GitHub (later)

We will upload this to GitHub after the website runs correctly on your
computer. The `.gitignore` file is already ready, so private files and
cache folders will not be uploaded.
