# Airport Services Database

A Flask + MySQL web app for managing airport accessibility service requests (wheelchair, blind assistance, mobility carts, language support) across airports, airlines, flights, passengers and staff.

Built as a team project for CS:4400 Database Systems at the University of Iowa (Spring 2026).

**Team**
- Zoe Leroux: data model (ER diagram), normalized schema and the Flask web app
- Riggen Snyder: triggers
- Maddie Ellsworth: formatting and project documentation

## Features

- **Normalized relational schema** — 7 tables with composite keys (`Flight`) and foreign-key rules (`RESTRICT`, `SET NULL`, `CASCADE`)
- **Full CRUD** for airports, airlines, passengers, flights, employees and service requests
- **Triggers**
  - `trg_after_request_insert` / `trg_after_request_update` write every new request and status change to an audit log
  - `trg_before_request_insert_check` blocks service requests on cancelled flights
- **Views** — `vw_ServiceRequest_Full` (all request details in one place) and `vw_Pending_Requests_By_Airport` (workload by airport)
- **Stored procedure and function** — `sp_UpdateRequestStatus` and `fn_CountRequestsByAirport`, both callable from the web UI
- **SQL showcase page** — five queries covering joins, aggregation, subqueries and views, with live results

## Project structure

```
app.py                  Flask routes
templates/              Jinja2 HTML templates
sql/airport_services.sql  Schema, sample data, triggers, views, procedure and function
requirements.txt
```

## Running it locally

1. **Create the database.** Run `sql/airport_services.sql` in MySQL Workbench, or from a terminal:
   ```
   mysql -u root -p < sql/airport_services.sql
   ```
2. **Install dependencies.**
   ```
   pip install -r requirements.txt
   ```
3. **Set your MySQL password** (the app reads it from an environment variable, so no password is stored in the code).
   - Mac/Linux: `export DB_PASSWORD="your_mysql_password"`
   - Windows (PowerShell): `$env:DB_PASSWORD="your_mysql_password"`

   Optional: `DB_HOST` (default `127.0.0.1`) and `DB_USER` (default `root`).
4. **Start the app.**
   ```
   python3 app.py
   ```
5. Open <http://127.0.0.1:5000> in your browser.

## Try the trigger

Go to **Service Requests → Add Service Request** and select flight **DL789 (2026-04-22)**, which is cancelled. The insert is blocked and the trigger's error message is shown. Status changes made through the edit page or the stored procedure appear on the **Audit Log** page.
