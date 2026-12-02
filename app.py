from flask import Flask, render_template, request, redirect, flash
import os
import mysql.connector

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-only-change-me")


def get_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        user=os.environ.get("DB_USER", "root"),
        passwd=os.environ.get("DB_PASSWORD", ""),
        database="airport_services"
    )


# HOME
@app.route("/")
def index():
    return render_template("index.html")



# AIRPORT  (Airport_ID, Airport_Code, City, State)
@app.route("/airports")
def airports():
    db = get_connection()
    c = db.cursor()
    c.execute("SELECT Airport_ID, Airport_Code, City, State FROM Airport")
    rows = c.fetchall()
    db.close()
    return render_template("airports.html", airports=rows)


@app.route("/add_airport", methods=["GET", "POST"])
def add_airport():
    if request.method == "POST":
        aid = request.form["Airport_ID"]
        code = request.form["Airport_Code"]
        city = request.form["City"]
        state = request.form["State"]
        db = get_connection()
        c = db.cursor()
        c.execute(
            "INSERT INTO Airport (Airport_ID, Airport_Code, City, State) VALUES (%s, %s, %s, %s)",
            (aid, code, city, state),
        )
        db.commit()
        db.close()
        return redirect("/airports")
    return render_template("add_airport.html")


@app.route("/edit_airport/<int:aid>", methods=["GET", "POST"])
def edit_airport(aid):
    db = get_connection()
    c = db.cursor()
    if request.method == "POST":
        code = request.form["Airport_Code"]
        city = request.form["City"]
        state = request.form["State"]
        c.execute(
            "UPDATE Airport SET Airport_Code=%s, City=%s, State=%s WHERE Airport_ID=%s",
            (code, city, state, aid),
        )
        db.commit()
        db.close()
        return redirect("/airports")
    c.execute("SELECT * FROM Airport WHERE Airport_ID=%s", (aid,))
    airport = c.fetchone()
    db.close()
    return render_template("edit_airport.html", airport=airport)


@app.route("/delete_airport/<int:aid>")
def delete_airport(aid):
    db = get_connection()
    c = db.cursor()
    c.execute("DELETE FROM Airport WHERE Airport_ID=%s", (aid,))
    db.commit()
    db.close()
    return redirect("/airports")


# AIRLINE  (Airline_ID, Airline_Code)
@app.route("/airlines")
def airlines():
    db = get_connection()
    c = db.cursor()
    c.execute("SELECT Airline_ID, Airline_Code FROM Airline")
    rows = c.fetchall()
    db.close()
    return render_template("airlines.html", airlines=rows)


@app.route("/add_airline", methods=["GET", "POST"])
def add_airline():
    if request.method == "POST":
        alid = request.form["Airline_ID"]
        code = request.form["Airline_Code"]
        db = get_connection()
        c = db.cursor()
        c.execute(
            "INSERT INTO Airline (Airline_ID, Airline_Code) VALUES (%s, %s)",
            (alid, code),
        )
        db.commit()
        db.close()
        return redirect("/airlines")
    return render_template("add_airline.html")


@app.route("/edit_airline/<int:alid>", methods=["GET", "POST"])
def edit_airline(alid):
    db = get_connection()
    c = db.cursor()
    if request.method == "POST":
        code = request.form["Airline_Code"]
        c.execute(
            "UPDATE Airline SET Airline_Code=%s WHERE Airline_ID=%s",
            (code, alid),
        )
        db.commit()
        db.close()
        return redirect("/airlines")
    c.execute("SELECT * FROM Airline WHERE Airline_ID=%s", (alid,))
    airline = c.fetchone()
    db.close()
    return render_template("edit_airline.html", airline=airline)


@app.route("/delete_airline/<int:alid>")
def delete_airline(alid):
    db = get_connection()
    c = db.cursor()
    c.execute("DELETE FROM Airline WHERE Airline_ID=%s", (alid,))
    db.commit()
    db.close()
    return redirect("/airlines")



# PASSENGER
@app.route("/passengers")
def passengers():
    db = get_connection()
    c = db.cursor()
    c.execute("SELECT Passenger_ID, First_Name, Last_Name, Email, Phone_Number FROM Passenger")
    rows = c.fetchall()
    db.close()
    return render_template("passengers.html", passengers=rows)


@app.route("/add_passenger", methods=["GET", "POST"])
def add_passenger():
    if request.method == "POST":
        pid = request.form["Passenger_ID"]
        fn = request.form["First_Name"]
        ln = request.form["Last_Name"]
        email = request.form["Email"]
        phone = request.form["Phone_Number"]
        db = get_connection()
        c = db.cursor()
        c.execute(
            "INSERT INTO Passenger VALUES (%s, %s, %s, %s, %s)",
            (pid, fn, ln, email, phone),
        )
        db.commit()
        db.close()
        return redirect("/passengers")
    return render_template("add_passenger.html")


@app.route("/edit_passenger/<int:pid>", methods=["GET", "POST"])
def edit_passenger(pid):
    db = get_connection()
    c = db.cursor()
    if request.method == "POST":
        fn = request.form["First_Name"]
        ln = request.form["Last_Name"]
        email = request.form["Email"]
        phone = request.form["Phone_Number"]
        c.execute(
            "UPDATE Passenger SET First_Name=%s, Last_Name=%s, Email=%s, Phone_Number=%s WHERE Passenger_ID=%s",
            (fn, ln, email, phone, pid),
        )
        db.commit()
        db.close()
        return redirect("/passengers")
    c.execute("SELECT * FROM Passenger WHERE Passenger_ID=%s", (pid,))
    passenger = c.fetchone()
    db.close()
    return render_template("edit_passenger.html", passenger=passenger)


@app.route("/delete_passenger/<int:pid>")
def delete_passenger(pid):
    db = get_connection()
    c = db.cursor()
    c.execute("DELETE FROM Passenger WHERE Passenger_ID=%s", (pid,))
    db.commit()
    db.close()
    return redirect("/passengers")


# FLIGHT
@app.route("/flights")
def flights():
    db = get_connection()
    c = db.cursor()
    c.execute(
        "SELECT f.Flight_Number, f.Flight_Date, f.Flight_Status, "
        "a.Airline_Code, f.Airline_ID "
        "FROM Flight f JOIN Airline a ON f.Airline_ID = a.Airline_ID"
    )
    rows = c.fetchall()
    db.close()
    return render_template("flights.html", flights=rows)


@app.route("/add_flight", methods=["GET", "POST"])
def add_flight():
    db = get_connection()
    c = db.cursor()
    if request.method == "POST":
        fnum = request.form["Flight_Number"]
        fdate = request.form["Flight_Date"]
        fstatus = request.form["Flight_Status"]
        alid = request.form["Airline_ID"]
        c.execute(
            "INSERT INTO Flight VALUES (%s, %s, %s, %s)",
            (fnum, fdate, fstatus, alid),
        )
        db.commit()
        db.close()
        return redirect("/flights")
    c.execute("SELECT Airline_ID, Airline_Code FROM Airline")
    airlines = c.fetchall()
    db.close()
    return render_template("add_flight.html", airlines=airlines)


@app.route("/edit_flight", methods=["GET", "POST"])
def edit_flight():
    db = get_connection()
    c = db.cursor()
    if request.method == "POST":
        orig_fnum = request.form["orig_Flight_Number"]
        orig_fdate = request.form["orig_Flight_Date"]
        fstatus = request.form["Flight_Status"]
        alid = request.form["Airline_ID"]
        c.execute(
            "UPDATE Flight SET Flight_Status=%s, Airline_ID=%s WHERE Flight_Number=%s AND Flight_Date=%s",
            (fstatus, alid, orig_fnum, orig_fdate),
        )
        db.commit()
        db.close()
        return redirect("/flights")
    fnum = request.args.get("fnum")
    fdate = request.args.get("fdate")
    c.execute("SELECT * FROM Flight WHERE Flight_Number=%s AND Flight_Date=%s", (fnum, fdate))
    flight = c.fetchone()
    c.execute("SELECT Airline_ID, Airline_Code FROM Airline")
    airlines = c.fetchall()
    db.close()
    return render_template("edit_flight.html", flight=flight, airlines=airlines)


@app.route("/delete_flight")
def delete_flight():
    fnum = request.args.get("fnum")
    fdate = request.args.get("fdate")
    db = get_connection()
    c = db.cursor()
    c.execute("DELETE FROM Flight WHERE Flight_Number=%s AND Flight_Date=%s", (fnum, fdate))
    db.commit()
    db.close()
    return redirect("/flights")



# EMPLOYEE
@app.route("/employees")
def employees():
    db = get_connection()
    c = db.cursor()
    c.execute(
        "SELECT e.Employee_ID, e.First_Name, e.Last_Name, e.Role, "
        "a.Airport_Code, e.Airport_ID "
        "FROM Employee e JOIN Airport a ON e.Airport_ID = a.Airport_ID"
    )
    rows = c.fetchall()
    db.close()
    return render_template("employees.html", employees=rows)


@app.route("/add_employee", methods=["GET", "POST"])
def add_employee():
    db = get_connection()
    c = db.cursor()
    if request.method == "POST":
        eid = request.form["Employee_ID"]
        fn = request.form["First_Name"]
        ln = request.form["Last_Name"]
        role = request.form["Role"]
        apid = request.form["Airport_ID"]
        c.execute(
            "INSERT INTO Employee VALUES (%s, %s, %s, %s, %s)",
            (eid, fn, ln, role, apid),
        )
        db.commit()
        db.close()
        return redirect("/employees")
    c.execute("SELECT Airport_ID, Airport_Code FROM Airport")
    airports = c.fetchall()
    db.close()
    return render_template("add_employee.html", airports=airports)


@app.route("/edit_employee/<int:eid>", methods=["GET", "POST"])
def edit_employee(eid):
    db = get_connection()
    c = db.cursor()
    if request.method == "POST":
        fn = request.form["First_Name"]
        ln = request.form["Last_Name"]
        role = request.form["Role"]
        apid = request.form["Airport_ID"]
        c.execute(
            "UPDATE Employee SET First_Name=%s, Last_Name=%s, Role=%s, Airport_ID=%s WHERE Employee_ID=%s",
            (fn, ln, role, apid, eid),
        )
        db.commit()
        db.close()
        return redirect("/employees")
    c.execute("SELECT * FROM Employee WHERE Employee_ID=%s", (eid,))
    employee = c.fetchone()
    c.execute("SELECT Airport_ID, Airport_Code FROM Airport")
    airports = c.fetchall()
    db.close()
    return render_template("edit_employee.html", employee=employee, airports=airports)


@app.route("/delete_employee/<int:eid>")
def delete_employee(eid):
    db = get_connection()
    c = db.cursor()
    c.execute("DELETE FROM Employee WHERE Employee_ID=%s", (eid,))
    db.commit()
    db.close()
    return redirect("/employees")



# SERVICE REQUEST
@app.route("/service_requests")
def service_requests():
    db = get_connection()
    c = db.cursor()
    c.execute(
        "SELECT sr.Request_ID, sr.Service_Name, sr.Request_Status, sr.Created_At, "
        "sr.Flight_Number, sr.Flight_Date, "
        "CONCAT(p.First_Name, ' ', p.Last_Name) AS Passenger, "
        "COALESCE(CONCAT(e.First_Name, ' ', e.Last_Name), 'Unassigned') AS Employee, "
        "al.Airline_Code, ap.Airport_Code, "
        "sr.Passenger_ID, sr.Employee_ID, sr.Airline_ID, sr.Airport_ID "
        "FROM ServiceRequest sr "
        "JOIN Passenger p ON sr.Passenger_ID = p.Passenger_ID "
        "LEFT JOIN Employee e ON sr.Employee_ID = e.Employee_ID "
        "JOIN Airline al ON sr.Airline_ID = al.Airline_ID "
        "JOIN Airport ap ON sr.Airport_ID = ap.Airport_ID "
        "ORDER BY sr.Request_ID"
    )
    rows = c.fetchall()
    db.close()
    return render_template("service_requests.html", requests=rows)


@app.route("/add_service_request", methods=["GET", "POST"])
def add_service_request():
    db = get_connection()
    c = db.cursor()
    if request.method == "POST":
        rid = request.form["Request_ID"]
        sname = request.form["Service_Name"]
        rstatus = request.form["Request_Status"]
        fnum = request.form["Flight_Number"]
        fdate = request.form["Flight_Date"]
        pid = request.form["Passenger_ID"]
        eid = request.form["Employee_ID"] or None
        alid = request.form["Airline_ID"]
        apid = request.form["Airport_ID"]
        try:
            c.execute(
                "INSERT INTO ServiceRequest (Request_ID, Service_Name, Request_Status, "
                "Flight_Number, Flight_Date, Passenger_ID, Employee_ID, Airline_ID, Airport_ID) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (rid, sname, rstatus, fnum, fdate, pid, eid, alid, apid),
            )
            db.commit()
            db.close()
            return redirect("/service_requests")
        except mysql.connector.Error as err:
            db.rollback()
            db.close()
            # This catches the trigger error for cancelled flights (Trigger 3)
            flash(str(err.msg), "error")
            return redirect("/add_service_request")
    # Fetch FK options for dropdowns
    c.execute("SELECT Flight_Number, Flight_Date, Flight_Status FROM Flight")
    flights = c.fetchall()
    c.execute("SELECT Passenger_ID, First_Name, Last_Name FROM Passenger")
    passengers = c.fetchall()
    c.execute("SELECT Employee_ID, First_Name, Last_Name FROM Employee")
    employees = c.fetchall()
    c.execute("SELECT Airline_ID, Airline_Code FROM Airline")
    airlines = c.fetchall()
    c.execute("SELECT Airport_ID, Airport_Code FROM Airport")
    airports = c.fetchall()
    db.close()
    return render_template(
        "add_service_request.html",
        flights=flights, passengers=passengers, employees=employees,
        airlines=airlines, airports=airports,
    )


@app.route("/edit_service_request/<int:rid>", methods=["GET", "POST"])
def edit_service_request(rid):
    db = get_connection()
    c = db.cursor()
    if request.method == "POST":
        sname = request.form["Service_Name"]
        rstatus = request.form["Request_Status"]
        fnum = request.form["Flight_Number"]
        fdate = request.form["Flight_Date"]
        pid = request.form["Passenger_ID"]
        eid = request.form["Employee_ID"] or None
        alid = request.form["Airline_ID"]
        apid = request.form["Airport_ID"]
        c.execute(
            "UPDATE ServiceRequest SET Service_Name=%s, Request_Status=%s, "
            "Flight_Number=%s, Flight_Date=%s, "
            "Passenger_ID=%s, Employee_ID=%s, Airline_ID=%s, Airport_ID=%s "
            "WHERE Request_ID=%s",
            (sname, rstatus, fnum, fdate, pid, eid, alid, apid, rid),
        )
        db.commit()
        db.close()
        return redirect("/service_requests")
    c.execute(
        "SELECT Request_ID, Service_Name, Request_Status, Created_At, "
        "Flight_Number, Flight_Date, Passenger_ID, Employee_ID, Airline_ID, Airport_ID "
        "FROM ServiceRequest WHERE Request_ID=%s", (rid,)
    )
    sr = c.fetchone()
    c.execute("SELECT Flight_Number, Flight_Date FROM Flight")
    flights = c.fetchall()
    c.execute("SELECT Passenger_ID, First_Name, Last_Name FROM Passenger")
    passengers = c.fetchall()
    c.execute("SELECT Employee_ID, First_Name, Last_Name FROM Employee")
    employees = c.fetchall()
    c.execute("SELECT Airline_ID, Airline_Code FROM Airline")
    airlines = c.fetchall()
    c.execute("SELECT Airport_ID, Airport_Code FROM Airport")
    airports = c.fetchall()
    db.close()
    return render_template(
        "edit_service_request.html",
        sr=sr, flights=flights, passengers=passengers,
        employees=employees, airlines=airlines, airports=airports,
    )


@app.route("/delete_service_request/<int:rid>")
def delete_service_request(rid):
    db = get_connection()
    c = db.cursor()
    c.execute("DELETE FROM ServiceRequest WHERE Request_ID=%s", (rid,))
    db.commit()
    db.close()
    return redirect("/service_requests")


# QUERIES PAGE  (Requirement 7b)
# Displays all 5 SQL queries with descriptions and live results
@app.route("/queries")
def queries():
    db = get_connection()
    c = db.cursor()

    query_data = []

    # Query 1 (JOIN)
    c.execute(
        "SELECT sr.Request_ID, sr.Service_Name, sr.Request_Status, "
        "CONCAT(p.First_Name, ' ', p.Last_Name) AS Passenger, "
        "sr.Flight_Number, sr.Flight_Date, f.Flight_Status "
        "FROM ServiceRequest sr "
        "JOIN Passenger p ON sr.Passenger_ID = p.Passenger_ID "
        "JOIN Flight f ON sr.Flight_Number = f.Flight_Number "
        "AND sr.Flight_Date = f.Flight_Date "
        "ORDER BY sr.Request_ID"
    )
    query_data.append({
        "number": 1,
        "title": "All Service Requests with Passenger and Flight Info",
        "tags": "JOIN",
        "description": "Displays each service request alongside the passenger who made it "
                       "and which flight it is tied to. Uses JOINs between ServiceRequest, "
                       "Passenger, and Flight.",
        "columns": ["Request ID", "Service", "Status", "Passenger",
                     "Flight #", "Date", "Flight Status"],
        "rows": c.fetchall(),
    })

    # Query 2 (JOIN)
    c.execute(
        "SELECT CONCAT(e.First_Name, ' ', e.Last_Name) AS Employee, "
        "e.Role, ap.Airport_Code, "
        "sr.Request_ID, sr.Service_Name, sr.Request_Status "
        "FROM Employee e "
        "JOIN Airport ap ON e.Airport_ID = ap.Airport_ID "
        "LEFT JOIN ServiceRequest sr ON e.Employee_ID = sr.Employee_ID "
        "ORDER BY e.Employee_ID"
    )
    query_data.append({
        "number": 2,
        "title": "Employees and Their Assigned Service Requests",
        "tags": "JOIN",
        "description": "Shows which employee is handling which service request and at which "
                       "airport. Uses JOINs between Employee, Airport, and ServiceRequest "
                       "(LEFT JOIN so employees with no assignments still appear).",
        "columns": ["Employee", "Role", "Airport", "Request ID", "Service", "Status"],
        "rows": c.fetchall(),
    })

    # Query 3 (JOIN + AGGREGATION)
    c.execute(
        "SELECT al.Airline_Code, "
        "COUNT(sr.Request_ID) AS Total_Requests, "
        "SUM(sr.Request_Status = 'Completed') AS Completed, "
        "SUM(sr.Request_Status = 'Pending') AS Pending, "
        "SUM(sr.Request_Status = 'Cancelled') AS Cancelled "
        "FROM Airline al "
        "LEFT JOIN ServiceRequest sr ON al.Airline_ID = sr.Airline_ID "
        "GROUP BY al.Airline_ID, al.Airline_Code "
        "ORDER BY Total_Requests DESC"
    )
    query_data.append({
        "number": 3,
        "title": "Service Requests Per Airline",
        "tags": "JOIN + AGGREGATION",
        "description": "Aggregates the total number of service requests for each airline, "
                       "broken down by status (Completed, Pending, Cancelled). Uses COUNT "
                       "and SUM with GROUP BY.",
        "columns": ["Airline", "Total Requests", "Completed", "Pending", "Cancelled"],
        "rows": c.fetchall(),
    })

    # Query 4 (AGGREGATION + JOIN)
    c.execute(
        "SELECT ap.Airport_Code, ap.City, sr.Service_Name, "
        "COUNT(*) AS Request_Count "
        "FROM ServiceRequest sr "
        "JOIN Airport ap ON sr.Airport_ID = ap.Airport_ID "
        "GROUP BY ap.Airport_ID, ap.Airport_Code, ap.City, sr.Service_Name "
        "ORDER BY ap.Airport_Code, Request_Count DESC"
    )
    query_data.append({
        "number": 4,
        "title": "Most Requested Service Types by Airport",
        "tags": "AGGREGATION + JOIN",
        "description": "Helps airport management plan staffing by showing the most common "
                       "service types requested at each airport. Uses COUNT with GROUP BY "
                       "across ServiceRequest and Airport.",
        "columns": ["Airport", "City", "Service Name", "Request Count"],
        "rows": c.fetchall(),
    })

    # Query 5 (SUBQUERY + VIEW)
    c.execute(
        "SELECT CONCAT(p.First_Name, ' ', p.Last_Name) AS Passenger, "
        "p.Email, sr.Service_Name, sr.Flight_Number, sr.Flight_Date, "
        "ap.Airport_Code "
        "FROM ServiceRequest sr "
        "JOIN Passenger p ON sr.Passenger_ID = p.Passenger_ID "
        "JOIN Airport ap ON sr.Airport_ID = ap.Airport_ID "
        "WHERE sr.Request_Status = 'Pending' "
        "AND ap.Airport_Code IN ("
        "  SELECT Airport_Code FROM vw_Pending_Requests_By_Airport "
        "  WHERE Total_Pending_Requests > 0"
        ") "
        "ORDER BY ap.Airport_Code, p.Last_Name"
    )
    query_data.append({
        "number": 5,
        "title": "Passengers with Pending Requests at Busy Airports",
        "tags": "SUBQUERY + VIEW",
        "description": "Finds passengers who have pending service requests, but only at airports "
                       "that currently have at least one pending request. Uses a subquery that "
                       "filters on the vw_Pending_Requests_By_Airport view.",
        "columns": ["Passenger", "Email", "Service", "Flight #", "Date", "Airport"],
        "rows": c.fetchall(),
    })

    db.close()
    return render_template("queries.html", query_data=query_data)



# AUDIT LOG  (showcases Triggers 1 & 2)
@app.route("/audit_log")
def audit_log():
    db = get_connection()
    c = db.cursor()
    c.execute(
        "SELECT Log_ID, Request_ID, Action_Type, Old_Status, New_Status, "
        "Changed_At, Changed_By "
        "FROM ServiceRequest_Log ORDER BY Log_ID DESC"
    )
    rows = c.fetchall()
    db.close()
    return render_template("audit_log.html", logs=rows)



# STORED PROCEDURE & FUNCTION DEMO  (Requirement 6)
@app.route("/procedure_demo", methods=["GET", "POST"])
def procedure_demo():
    db = get_connection()
    c = db.cursor()
    proc_result = None
    fn_result = None
    fn_code = request.args.get("fn_airport", "")

    if request.method == "POST":
        rid = request.form["Request_ID"]
        new_status = request.form["New_Status"]
        try:
            c.callproc("sp_UpdateRequestStatus", [int(rid), new_status])
            for res in c.stored_results():
                row = res.fetchone()
                if row:
                    proc_result = row[0]
            db.commit()
        except mysql.connector.Error as err:
            db.rollback()
            proc_result = "Error: " + str(err.msg)

    # Function demo
    if fn_code:
        c.execute("SELECT fn_CountRequestsByAirport(%s)", (fn_code,))
        fn_result = c.fetchone()[0]

    c.execute("SELECT Request_ID, Service_Name, Request_Status FROM ServiceRequest ORDER BY Request_ID")
    requests_list = c.fetchall()
    c.execute("SELECT Airport_Code FROM Airport ORDER BY Airport_Code")
    airport_codes = [row[0] for row in c.fetchall()]
    db.close()
    return render_template("procedure_demo.html",
                           requests_list=requests_list,
                           proc_result=proc_result,
                           airport_codes=airport_codes,
                           fn_result=fn_result,
                           fn_code=fn_code)


if __name__ == "__main__":
    app.run(debug=True)
