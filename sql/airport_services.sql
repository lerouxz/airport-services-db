-- ============================================================
-- Airport Services Database
-- Deliverable 5: Full SQL Implementation
-- ============================================================

CREATE DATABASE IF NOT EXISTS airport_services;
USE airport_services;

-- ============================
-- DROP TABLES (for clean reruns)
-- ============================
DROP TABLE IF EXISTS ServiceRequest;
DROP TABLE IF EXISTS Employee;
DROP TABLE IF EXISTS Airport;
DROP TABLE IF EXISTS Flight;
DROP TABLE IF EXISTS Airline;
DROP TABLE IF EXISTS Passenger;
DROP TABLE IF EXISTS ServiceRequest_Log;

-- ============================
-- CREATE TABLES (DDL)
-- ============================

CREATE TABLE Airport (
    Airport_ID      INT             PRIMARY KEY,
    Airport_Code    VARCHAR(10)     NOT NULL UNIQUE,
    City            VARCHAR(50)     NOT NULL,
    State           VARCHAR(50)     NOT NULL
);

CREATE TABLE Airline (
    Airline_ID      INT             PRIMARY KEY,
    Airline_Code    VARCHAR(10)     NOT NULL UNIQUE
);

CREATE TABLE Passenger (
    Passenger_ID    INT             PRIMARY KEY,
    First_Name      VARCHAR(50)     NOT NULL,
    Last_Name       VARCHAR(50)     NOT NULL,
    Email           VARCHAR(100)    NOT NULL UNIQUE,
    Phone_Number    VARCHAR(20)
);

CREATE TABLE Flight (
    Flight_Number   VARCHAR(10)     NOT NULL,
    Flight_Date     DATE            NOT NULL,
    Flight_Status   VARCHAR(20)     NOT NULL DEFAULT 'Scheduled',
    Airline_ID      INT             NOT NULL,
    PRIMARY KEY (Flight_Number, Flight_Date),
    FOREIGN KEY (Airline_ID) REFERENCES Airline(Airline_ID)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE Employee (
    Employee_ID     INT             PRIMARY KEY,
    First_Name      VARCHAR(50)     NOT NULL,
    Last_Name       VARCHAR(50)     NOT NULL,
    Role            VARCHAR(50)     NOT NULL,
    Airport_ID      INT             NOT NULL,
    FOREIGN KEY (Airport_ID) REFERENCES Airport(Airport_ID)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE ServiceRequest (
    Request_ID      INT             PRIMARY KEY,
    Service_Name    VARCHAR(50)     NOT NULL,
    Request_Status  VARCHAR(20)     NOT NULL DEFAULT 'Pending',
    Created_At      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Flight_Number   VARCHAR(10)     NOT NULL,
    Flight_Date     DATE            NOT NULL,
    Passenger_ID    INT             NOT NULL,
    Employee_ID     INT,
    Airline_ID      INT             NOT NULL,
    Airport_ID      INT             NOT NULL,
    FOREIGN KEY (Flight_Number, Flight_Date) REFERENCES Flight(Flight_Number, Flight_Date)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (Passenger_ID) REFERENCES Passenger(Passenger_ID)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (Airline_ID)   REFERENCES Airline(Airline_ID)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (Airport_ID)   REFERENCES Airport(Airport_ID)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (Employee_ID)  REFERENCES Employee(Employee_ID)
        ON DELETE SET NULL ON UPDATE CASCADE
);

-- Audit/log table used by triggers
CREATE TABLE ServiceRequest_Log (
    Log_ID          INT             PRIMARY KEY AUTO_INCREMENT,
    Request_ID      INT             NOT NULL,
    Action_Type     VARCHAR(10)     NOT NULL,   -- 'INSERT', 'UPDATE', 'DELETE'
    Old_Status      VARCHAR(20),
    New_Status      VARCHAR(20),
    Changed_At      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Changed_By      VARCHAR(100)    NOT NULL DEFAULT 'system'
);


-- ============================
-- INSERT DATA (DML)
-- ============================

-- Airport
INSERT INTO Airport VALUES
(1, 'ORD', 'Chicago',     'IL'),
(2, 'DEN', 'Denver',      'CO'),
(3, 'DFW', 'Dallas',      'TX'),
(4, 'LAX', 'Los Angeles', 'CA'),
(5, 'ATL', 'Atlanta',     'GA');

-- Airline
INSERT INTO Airline VALUES
(1, 'UA'),
(2, 'AA'),
(3, 'DL'),
(4, 'SW'),
(5, 'AS');

-- Passenger
INSERT INTO Passenger VALUES
(101, 'Zoe',  'Leroux',  'zoe@example.com',  '555-1111'),
(102, 'Maya', 'Chen',    'maya@example.com', '555-2222'),
(103, 'Luis', 'Ramirez', 'lram@example.com', '555-3333'),
(104, 'Ava',  'Patel',   'ava@example.com',  '555-4444'),
(105, 'Noah', 'Kim',     'noah@example.com', '555-5555');

-- Flight
INSERT INTO Flight VALUES
('UA123', '2026-04-20', 'On Time',   1),
('UA123', '2026-04-21', 'Delayed',   1),
('AA456', '2026-04-20', 'On Time',   2),
('DL789', '2026-04-22', 'Cancelled', 3),
('SW555', '2026-04-23', 'On Time',   4);

-- Employee
INSERT INTO Employee VALUES
(9001, 'Sarah', 'Jones', 'Agent',       1),
(9002, 'Mark',  'Lee',   'Supervisor',  1),
(9003, 'Priya', 'Singh', 'Agent',       2),
(9004, 'Tom',   'Baker', 'Coordinator', 3),
(9005, 'Emily', 'Wong',  'Agent',       4);

-- ServiceRequest  (added Request_Status and Created_At)
INSERT INTO ServiceRequest VALUES
(5001, 'Wheelchair',       'Completed', '2026-04-19 08:00:00', 'UA123', '2026-04-20', 101, 9001, 1, 1),
(5002, 'Blind Assistance', 'Pending',   '2026-04-20 09:15:00', 'UA123', '2026-04-21', 102, 9002, 1, 1),
(5003, 'Mobility Cart',    'Completed', '2026-04-19 11:30:00', 'AA456', '2026-04-20', 103, 9003, 2, 2),
(5004, 'Wheelchair',       'Cancelled', '2026-04-21 14:00:00', 'DL789', '2026-04-22', 104, 9004, 3, 3),
(5005, 'Language Support', 'Pending',   '2026-04-22 10:45:00', 'SW555', '2026-04-23', 105, 9005, 4, 4);


-- ============================
-- TRIGGERS
-- ============================

DELIMITER $$

-- Trigger 1: Log every new ServiceRequest insertion
-- Fires after a new service request is created; records the event in ServiceRequest_Log.
CREATE TRIGGER trg_after_request_insert
AFTER INSERT ON ServiceRequest
FOR EACH ROW
BEGIN
    INSERT INTO ServiceRequest_Log (Request_ID, Action_Type, Old_Status, New_Status, Changed_By)
    VALUES (NEW.Request_ID, 'INSERT', NULL, NEW.Request_Status, USER());
END$$

-- Trigger 2: Log status changes on ServiceRequest updates
-- Fires after any update; records old and new status so changes are auditable.
CREATE TRIGGER trg_after_request_update
AFTER UPDATE ON ServiceRequest
FOR EACH ROW
BEGIN
    IF OLD.Request_Status <> NEW.Request_Status THEN
        INSERT INTO ServiceRequest_Log (Request_ID, Action_Type, Old_Status, New_Status, Changed_By)
        VALUES (NEW.Request_ID, 'UPDATE', OLD.Request_Status, NEW.Request_Status, USER());
    END IF;
END$$

-- Trigger 3: Block service requests for cancelled flights
-- Fires before insert; raises an error if the passenger tries to book a service
-- on a flight that is already marked Cancelled.
CREATE TRIGGER trg_before_request_insert_check
BEFORE INSERT ON ServiceRequest
FOR EACH ROW
BEGIN
    DECLARE v_status VARCHAR(20);
    SELECT Flight_Status INTO v_status
    FROM Flight
    WHERE Flight_Number = NEW.Flight_Number
      AND Flight_Date   = NEW.Flight_Date;

    IF v_status = 'Cancelled' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Cannot create a service request for a cancelled flight.';
    END IF;
END$$

DELIMITER ;


-- ============================
-- VIEWS
-- ============================

-- View 1: Full service request details (joins all major tables)
-- Useful for staff dashboards that need passenger, flight, employee, and airport info in one place.
CREATE OR REPLACE VIEW vw_ServiceRequest_Full AS
SELECT
    sr.Request_ID,
    sr.Service_Name,
    sr.Request_Status,
    sr.Created_At,
    CONCAT(p.First_Name, ' ', p.Last_Name) AS Passenger_Name,
    p.Email                                AS Passenger_Email,
    sr.Flight_Number,
    sr.Flight_Date,
    f.Flight_Status,
    al.Airline_Code,
    CONCAT(e.First_Name, ' ', e.Last_Name) AS Employee_Name,
    e.Role                                 AS Employee_Role,
    ap.Airport_Code,
    ap.City                                AS Airport_City
FROM ServiceRequest sr
JOIN Passenger  p  ON sr.Passenger_ID  = p.Passenger_ID
JOIN Flight     f  ON sr.Flight_Number = f.Flight_Number
                   AND sr.Flight_Date  = f.Flight_Date
JOIN Airline    al ON sr.Airline_ID    = al.Airline_ID
JOIN Airport    ap ON sr.Airport_ID    = ap.Airport_ID
LEFT JOIN Employee e ON sr.Employee_ID = e.Employee_ID;


-- View 2: Summary of pending requests per airport
-- Useful for airport operations managers to quickly see workload by location.
CREATE OR REPLACE VIEW vw_Pending_Requests_By_Airport AS
SELECT
    ap.Airport_Code,
    ap.City,
    COUNT(sr.Request_ID)   AS Total_Pending_Requests,
    GROUP_CONCAT(sr.Service_Name ORDER BY sr.Service_Name SEPARATOR ', ') AS Service_Types
FROM ServiceRequest sr
JOIN Airport ap ON sr.Airport_ID = ap.Airport_ID
WHERE sr.Request_Status = 'Pending'
GROUP BY ap.Airport_ID, ap.Airport_Code, ap.City;


-- ============================
-- SQL QUERIES
-- ============================

-- Query 1 (JOIN): All service requests with passenger and flight info
-- Shows each request alongside who made it and which flight it's tied to.
SELECT
    sr.Request_ID,
    sr.Service_Name,
    sr.Request_Status,
    CONCAT(p.First_Name, ' ', p.Last_Name) AS Passenger,
    sr.Flight_Number,
    sr.Flight_Date,
    f.Flight_Status
FROM ServiceRequest sr
JOIN Passenger p ON sr.Passenger_ID = p.Passenger_ID
JOIN Flight    f ON sr.Flight_Number = f.Flight_Number
                AND sr.Flight_Date   = f.Flight_Date
ORDER BY sr.Request_ID;


-- Query 2 (JOIN): Employees and their assigned service requests
-- Lets supervisors see which employee is handling what, and at which airport.
SELECT
    CONCAT(e.First_Name, ' ', e.Last_Name) AS Employee,
    e.Role,
    ap.Airport_Code,
    sr.Request_ID,
    sr.Service_Name,
    sr.Request_Status
FROM Employee e
JOIN Airport        ap ON e.Airport_ID   = ap.Airport_ID
LEFT JOIN ServiceRequest sr ON e.Employee_ID = sr.Employee_ID
ORDER BY e.Employee_ID;


-- Query 3 (JOIN + AGGREGATION): Number of service requests per airline
-- Useful for airlines to understand their service demand.
SELECT
    al.Airline_Code,
    COUNT(sr.Request_ID)  AS Total_Requests,
    SUM(sr.Request_Status = 'Completed') AS Completed,
    SUM(sr.Request_Status = 'Pending')   AS Pending,
    SUM(sr.Request_Status = 'Cancelled') AS Cancelled
FROM Airline al
LEFT JOIN ServiceRequest sr ON al.Airline_ID = sr.Airline_ID
GROUP BY al.Airline_ID, al.Airline_Code
ORDER BY Total_Requests DESC;


-- Query 4 (AGGREGATION + JOIN): Most requested service types by airport
-- Helps airport management plan staffing around common service types.
SELECT
    ap.Airport_Code,
    ap.City,
    sr.Service_Name,
    COUNT(*) AS Request_Count
FROM ServiceRequest sr
JOIN Airport ap ON sr.Airport_ID = ap.Airport_ID
GROUP BY ap.Airport_ID, ap.Airport_Code, ap.City, sr.Service_Name
ORDER BY ap.Airport_Code, Request_Count DESC;


-- Query 5 (SUBQUERY + VIEW): Passengers with pending requests at airports that
--          have at least one pending request (uses vw_Pending_Requests_By_Airport)
-- Demonstrates a subquery filtering on airports returned by the view.
SELECT
    CONCAT(p.First_Name, ' ', p.Last_Name) AS Passenger,
    p.Email,
    sr.Service_Name,
    sr.Flight_Number,
    sr.Flight_Date,
    ap.Airport_Code
FROM ServiceRequest sr
JOIN Passenger p  ON sr.Passenger_ID = p.Passenger_ID
JOIN Airport   ap ON sr.Airport_ID   = ap.Airport_ID
WHERE sr.Request_Status = 'Pending'
  AND ap.Airport_Code IN (
      SELECT Airport_Code
      FROM vw_Pending_Requests_By_Airport
      WHERE Total_Pending_Requests > 0
  )
ORDER BY ap.Airport_Code, p.Last_Name;


-- ============================
-- STORED PROCEDURE & FUNCTION
-- ============================

DROP PROCEDURE IF EXISTS sp_UpdateRequestStatus;
DROP FUNCTION IF EXISTS fn_CountRequestsByAirport;

DELIMITER $$

-- Procedure: Update the status of a service request
-- Input parameters: the Request_ID to update and the new status string.
-- Raises an error if the request does not exist.
CREATE PROCEDURE sp_UpdateRequestStatus (
    IN  p_Request_ID    INT,
    IN  p_New_Status    VARCHAR(20)
)
BEGIN
    DECLARE v_count INT DEFAULT 0;

    SELECT COUNT(*) INTO v_count
    FROM ServiceRequest
    WHERE Request_ID = p_Request_ID;

    IF v_count = 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Service request not found.';
    ELSE
        UPDATE ServiceRequest
        SET    Request_Status = p_New_Status
        WHERE  Request_ID     = p_Request_ID;

        SELECT CONCAT('Request ', p_Request_ID, ' updated to: ', p_New_Status) AS Result;
    END IF;
END$$


-- Function: Return the total number of service requests for a given airport code
-- Input parameter: Airport_Code (e.g., 'ORD').
-- Returns an INT count; returns 0 if the airport code is not found.
CREATE FUNCTION fn_CountRequestsByAirport (
    p_Airport_Code VARCHAR(10)
)
RETURNS INT
READS SQL DATA
DETERMINISTIC
BEGIN
    DECLARE v_total INT DEFAULT 0;

    SELECT COUNT(*) INTO v_total
    FROM ServiceRequest sr
    JOIN Airport ap ON sr.Airport_ID = ap.Airport_ID
    WHERE ap.Airport_Code = p_Airport_Code;

    RETURN v_total;
END$$

DELIMITER ;


-- ============================
-- DEMO / TEST CALLS
-- ============================

-- Test the procedure (update request 5002 from Pending to In Progress)
CALL sp_UpdateRequestStatus(5002, 'In Progress');

-- Test the function
SELECT fn_CountRequestsByAirport('ORD') AS Requests_At_ORD;

-- Confirm the trigger fired for the status update above
SELECT * FROM ServiceRequest_Log ORDER BY Log_ID;

-- Preview both views
SELECT * FROM vw_ServiceRequest_Full;
SELECT * FROM vw_Pending_Requests_By_Airport;
SELECT * FROM ServiceRequest;
