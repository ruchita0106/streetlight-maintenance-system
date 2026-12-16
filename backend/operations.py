import mysql.connector

from backend.db import get_connection


# ---------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------
def run_write_query(query, values):
    """Run INSERT / UPDATE / DELETE. Commit on success, rollback on failure."""
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(query, values)
        connection.commit()
        return True
    except mysql.connector.Error as error:
        if connection:
            connection.rollback()
        raise error
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def run_read_query(query, values=None):
    """Run SELECT and return a list of dictionaries."""
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, values or ())
        return cursor.fetchall()
    except mysql.connector.Error as error:
        raise error
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def friendly_error(error):
    """Turn a MySQL error into a message a normal user can understand."""
    code = getattr(error, "errno", None)
    if code == 1062:
        return "Duplicate entry: that area name or pole number already exists."
    if code == 1451:
        return ("Cannot delete this record because other records depend on it. "
                "Delete the dependent complaints / streetlights first.")
    if code == 1452:
        return "The selected area or streetlight does not exist."
    if code == 3819:
        return "Invalid status value."
    if code in (1045, 1049, 2003):
        return ("Could not connect to the database. Check that MySQL is running "
                "and that backend/db.py has the correct password and database name.")
    return str(error)


# ---------------------------------------------------------------
# Areas
# ---------------------------------------------------------------
def add_area(area_name, city, pin_code, registration_date):
    query = """
        INSERT INTO areas (area_name, city, pin_code, registration_date)
        VALUES (%s, %s, %s, %s)
    """
    return run_write_query(query, (area_name, city, pin_code, registration_date))


def get_areas():
    return run_read_query("SELECT * FROM areas ORDER BY area_name")


def update_area(area_id, area_name, city, pin_code):
    query = """
        UPDATE areas
        SET area_name=%s, city=%s, pin_code=%s
        WHERE area_id=%s
    """
    return run_write_query(query, (area_name, city, pin_code, area_id))


def delete_area(area_id):
    return run_write_query("DELETE FROM areas WHERE area_id=%s", (area_id,))


# ---------------------------------------------------------------
# Streetlights
# ---------------------------------------------------------------
def add_streetlight(area_id, pole_number, light_type,
                    location_description, installation_date):
    query = """
        INSERT INTO streetlights
            (area_id, pole_number, light_type,
             location_description, installation_date)
        VALUES (%s, %s, %s, %s, %s)
    """
    return run_write_query(
        query,
        (area_id, pole_number, light_type,
         location_description, installation_date),
    )


def get_streetlights():
    query = """
        SELECT s.light_id, s.area_id, s.pole_number,
               s.light_type, s.location_description,
               s.installation_date, s.status,
               a.area_name, a.city
        FROM streetlights s
        INNER JOIN areas a ON s.area_id = a.area_id
        ORDER BY s.light_id
    """
    return run_read_query(query)


def update_streetlight(light_id, light_type, location_description, status):
    query = """
        UPDATE streetlights
        SET light_type=%s,
            location_description=%s,
            status=%s
        WHERE light_id=%s
    """
    return run_write_query(
        query, (light_type, location_description, status, light_id)
    )


def delete_streetlight(light_id):
    return run_write_query(
        "DELETE FROM streetlights WHERE light_id=%s", (light_id,)
    )


# ---------------------------------------------------------------
# Complaints
# ---------------------------------------------------------------
def add_complaint(light_id, reported_by, phone,
                  issue_description, reported_date):
    query = """
        INSERT INTO complaints
            (light_id, reported_by, phone,
             issue_description, reported_date)
        VALUES (%s, %s, %s, %s, %s)
    """
    return run_write_query(
        query,
        (light_id, reported_by, phone, issue_description, reported_date),
    )


def get_complaints():
    query = """
        SELECT c.complaint_id, c.light_id,
               c.reported_by, c.phone,
               c.issue_description, c.reported_date,
               c.status, s.pole_number,
               a.area_name, a.city
        FROM complaints c
        INNER JOIN streetlights s ON c.light_id = s.light_id
        INNER JOIN areas a ON s.area_id = a.area_id
        ORDER BY c.complaint_id DESC
    """
    return run_read_query(query)


def update_complaint(complaint_id, status):
    query = "UPDATE complaints SET status=%s WHERE complaint_id=%s"
    return run_write_query(query, (status, complaint_id))


def delete_complaint(complaint_id):
    return run_write_query(
        "DELETE FROM complaints WHERE complaint_id=%s", (complaint_id,)
    )


# ---------------------------------------------------------------
# Dropdown options
# ---------------------------------------------------------------
def get_area_options():
    return run_read_query(
        "SELECT area_id, area_name FROM areas ORDER BY area_name"
    )


def get_light_options():
    return run_read_query(
        "SELECT light_id, pole_number FROM streetlights ORDER BY pole_number"
    )


# ---------------------------------------------------------------
# Dashboard counts
# ---------------------------------------------------------------
def get_total_areas():
    rows = run_read_query("SELECT COUNT(*) AS total FROM areas")
    return rows[0]["total"]


def get_total_lights():
    rows = run_read_query("SELECT COUNT(*) AS total FROM streetlights")
    return rows[0]["total"]


def get_faulty_lights():
    rows = run_read_query(
        "SELECT COUNT(*) AS total FROM streetlights WHERE status='FAULTY'"
    )
    return rows[0]["total"]


def get_pending_complaints():
    rows = run_read_query(
        """
        SELECT COUNT(*) AS total
        FROM complaints
        WHERE status IN ('OPEN', 'IN_PROGRESS')
        """
    )
    return rows[0]["total"]


# ---------------------------------------------------------------
# Aggregate reports (GROUP BY / LEFT JOIN)
# ---------------------------------------------------------------
def get_lights_per_area():
    """LEFT JOIN keeps areas that have no streetlights (count = 0)."""
    query = """
        SELECT a.area_name, COUNT(s.light_id) AS total_lights
        FROM areas a
        LEFT JOIN streetlights s ON a.area_id = s.area_id
        GROUP BY a.area_id, a.area_name
        ORDER BY a.area_name
    """
    return run_read_query(query)


def get_complaints_by_status():
    return run_read_query(
        """
        SELECT status, COUNT(*) AS total_complaints
        FROM complaints
        GROUP BY status
        ORDER BY total_complaints DESC
        """
    )


def get_lights_by_status():
    return run_read_query(
        """
        SELECT status, COUNT(*) AS total_lights
        FROM streetlights
        GROUP BY status
        ORDER BY total_lights DESC
        """
    )
