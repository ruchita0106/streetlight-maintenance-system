# Smart Streetlight Maintenance & Complaint Management System

A beginner-friendly capstone project built with **Python, MySQL 8+, Streamlit and Pandas**.
It manages areas, streetlights and public complaints with full CRUD, joins,
aggregate reports and CSV export.

## Features
- Area, Streetlight and Complaint modules: Create, Read, Update, Delete
- Dashboard: total areas, total lights, faulty lights, pending complaints
- Summary reports: lights per area (LEFT JOIN + GROUP BY), lights by status, complaints by status
- Input validation (PIN code, phone number, required fields)
- Friendly messages for duplicate entries and foreign-key restrictions
- CSV download for areas, streetlights and complaints
- Parameterized queries (protects against SQL injection), commit / rollback handling

## Project structure
```
streetlight_project/
|-- backend/
|   |-- __init__.py
|   |-- db.py            # database connection
|   |-- operations.py    # all SQL operations as functions
|-- app.py               # Streamlit user interface
|-- test_db.py           # connection test
|-- database.sql         # tables + sample data
|-- queries.sql          # JOIN / GROUP BY / UPDATE / DELETE practice queries
|-- requirements.txt
```

## Setup (Windows)
1. Install **Python 3.10+** and **MySQL 8+** (with MySQL Workbench).
2. Open the project folder in a terminal and create a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Open MySQL Workbench and run **database.sql** (creates `streetlight_db`, tables, sample data).
4. Open **backend/db.py** and replace `YOUR_MYSQL_PASSWORD` with your MySQL root password
   (or set the `DB_PASSWORD` environment variable). Do not upload your real password to GitHub.
5. Test the connection:
   ```
   python test_db.py
   ```
   Expected output: `MySQL Connected Successfully!`
6. Start the app:
   ```
   streamlit run app.py
   ```
   If the command is not found, use `python -m streamlit run app.py`.

## Common errors
| Problem | Solution |
|---|---|
| Access denied for user | Check the password in `backend/db.py` |
| Unknown database streetlight_db | Run `database.sql` first |
| No module named mysql | Activate `.venv` and run `pip install -r requirements.txt` |
| Duplicate entry | Area name and pole number must be unique |
| Cannot delete parent row | Delete the dependent complaints / streetlights first |
| streamlit command not found | Use `python -m streamlit run app.py` |

## Database design
`AREAS (1) --- (many) STREETLIGHTS (1) --- (many) COMPLAINTS`
Status values are restricted with CHECK constraints:
streetlights: WORKING, FAULTY, UNDER_REPAIR; complaints: OPEN, IN_PROGRESS, RESOLVED, CLOSED.
