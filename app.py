import mysql.connector
import pandas as pd
import streamlit as st

from backend import operations as ops

st.set_page_config(
    page_title="Smart Streetlight System",
    page_icon="💡",
    layout="wide",
)

st.title("💡 Smart Streetlight Maintenance System")
st.caption("Municipal streetlight and complaint tracking dashboard")

LIGHT_TYPES = ["LED", "SOLAR", "HALOGEN"]
LIGHT_STATUSES = ["WORKING", "FAULTY", "UNDER_REPAIR"]
COMPLAINT_STATUSES = ["OPEN", "IN_PROGRESS", "RESOLVED", "CLOSED"]


# ---------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------
def show_error(error):
    st.error(ops.friendly_error(error))


def show_data(data):
    if data:
        df = pd.DataFrame(data)
        try:
            st.dataframe(df, width="stretch")          # newer Streamlit
        except TypeError:
            st.dataframe(df, use_container_width=True)  # older Streamlit
    else:
        st.info("No records found.")


def show_csv_button(data, label, file_name):
    if data:
        csv_data = pd.DataFrame(data).to_csv(index=False)
        st.download_button(label, csv_data, file_name, "text/csv")


def form_key(name):
    """Forms get a new key after every successful save, which shows an
    empty form. After a validation error the key stays the same, so the
    user's typed values are kept."""
    return f"{name}_{st.session_state.get('form_version', 0)}"


def success_and_refresh(message):
    """Remember a success message, then reload the page so that
    dropdowns and tables show the newest data."""
    st.session_state["flash"] = message
    st.session_state["form_version"] = st.session_state.get("form_version", 0) + 1
    st.rerun()


# Show the message saved by success_and_refresh() (if any).
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

menu = st.sidebar.selectbox(
    "Choose a module",
    ["Dashboard", "Area Management",
     "Streetlight Management", "Complaint Management"],
)


# ---------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------
if menu == "Dashboard":
    st.header("Dashboard Overview")
    try:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Areas", ops.get_total_areas())
        col2.metric("Total Streetlights", ops.get_total_lights())
        col3.metric("Faulty Lights", ops.get_faulty_lights())
        col4.metric("Pending Complaints", ops.get_pending_complaints())

        st.subheader("Summary Reports")
        left, middle, right = st.columns(3)
        with left:
            st.caption("Streetlights per area (LEFT JOIN + GROUP BY)")
            show_data(ops.get_lights_per_area())
        with middle:
            st.caption("Streetlights by status")
            show_data(ops.get_lights_by_status())
        with right:
            st.caption("Complaints by status")
            show_data(ops.get_complaints_by_status())

        st.subheader("Streetlight Report")
        show_data(ops.get_streetlights())

        st.subheader("Complaint Report")
        show_data(ops.get_complaints())
    except mysql.connector.Error as error:
        show_error(error)


# ---------------------------------------------------------------
# Area management
# ---------------------------------------------------------------
elif menu == "Area Management":
    st.header("Area Management")
    tab1, tab2, tab3, tab4 = st.tabs(
        ["Add Area", "View Areas", "Update Area", "Delete Area"]
    )

    with tab1:
        with st.form(form_key("add_area_form")):
            area_name = st.text_input("Area Name")
            city = st.text_input("City")
            pin_code = st.text_input("PIN Code")
            registration_date = st.date_input("Registration Date")
            submitted = st.form_submit_button("Add Area")

        if submitted:
            if not area_name.strip() or not city.strip():
                st.warning("Area name and city are required.")
            elif len(pin_code) != 6 or not pin_code.isdigit():
                st.warning("Enter a valid 6-digit PIN code.")
            else:
                try:
                    ops.add_area(area_name.strip(), city.strip(),
                                 pin_code, registration_date)
                    success_and_refresh("Area added successfully.")
                except mysql.connector.Error as error:
                    show_error(error)

    with tab2:
        try:
            areas = ops.get_areas()
            show_data(areas)
            show_csv_button(areas, "Download Areas CSV", "areas.csv")
        except mysql.connector.Error as error:
            show_error(error)

    with tab3:
        try:
            areas = ops.get_areas()
            if areas:
                selected_id = st.selectbox(
                    "Select Area ID", [row["area_id"] for row in areas],
                    key="upd_area_id",
                )
                selected = next(r for r in areas if r["area_id"] == selected_id)
                new_name = st.text_input(
                    "Area Name", value=selected["area_name"],
                    key=f"upd_area_name_{selected_id}")
                new_city = st.text_input(
                    "City", value=selected["city"],
                    key=f"upd_area_city_{selected_id}")
                new_pin = st.text_input(
                    "PIN Code", value=selected["pin_code"],
                    key=f"upd_area_pin_{selected_id}")
                if st.button("Update Area"):
                    if not new_name.strip() or not new_city.strip():
                        st.warning("Area name and city are required.")
                    elif len(new_pin) != 6 or not new_pin.isdigit():
                        st.warning("Enter a valid 6-digit PIN code.")
                    else:
                        ops.update_area(selected_id, new_name.strip(),
                                        new_city.strip(), new_pin)
                        success_and_refresh("Area updated successfully.")
            else:
                st.info("Add an area first.")
        except mysql.connector.Error as error:
            show_error(error)

    with tab4:
        try:
            areas = ops.get_areas()
            if areas:
                selected_id = st.selectbox(
                    "Area ID to delete", [row["area_id"] for row in areas],
                    key="del_area_id",
                )
                if st.button("Delete Area"):
                    ops.delete_area(selected_id)
                    success_and_refresh("Area deleted successfully.")
                st.caption("If streetlights refer to this area, "
                           "MySQL will prevent deletion.")
            else:
                st.info("No areas available.")
        except mysql.connector.Error as error:
            show_error(error)


# ---------------------------------------------------------------
# Streetlight management
# ---------------------------------------------------------------
elif menu == "Streetlight Management":
    st.header("Streetlight Management")
    tab1, tab2, tab3, tab4 = st.tabs(
        ["Add Streetlight", "View Streetlights",
         "Update Streetlight", "Delete Streetlight"]
    )

    with tab1:
        try:
            areas = ops.get_area_options()
            if areas:
                area_map = {row["area_name"]: row["area_id"] for row in areas}
                with st.form(form_key("add_light_form")):
                    area_name = st.selectbox("Area", list(area_map.keys()))
                    pole_number = st.text_input("Pole Number")
                    light_type = st.selectbox("Light Type", LIGHT_TYPES)
                    location_description = st.text_input("Location Description")
                    installation_date = st.date_input("Installation Date")
                    submitted = st.form_submit_button("Add Streetlight")

                if submitted:
                    if not pole_number.strip():
                        st.warning("Pole number is required.")
                    elif not location_description.strip():
                        st.warning("Location description is required.")
                    else:
                        ops.add_streetlight(
                            area_map[area_name], pole_number.strip(),
                            light_type, location_description.strip(),
                            installation_date,
                        )
                        success_and_refresh("Streetlight added successfully.")
            else:
                st.warning("Register an area before adding a light.")
        except mysql.connector.Error as error:
            show_error(error)

    with tab2:
        try:
            lights = ops.get_streetlights()
            show_data(lights)
            show_csv_button(lights, "Download Streetlights CSV",
                            "streetlights.csv")
        except mysql.connector.Error as error:
            show_error(error)

    with tab3:
        try:
            lights = ops.get_streetlights()
            if lights:
                selected_id = st.selectbox(
                    "Select Light ID", [row["light_id"] for row in lights],
                    key="upd_light_id",
                )
                selected = next(r for r in lights if r["light_id"] == selected_id)
                type_options = list(LIGHT_TYPES)
                if selected["light_type"] not in type_options:
                    type_options.append(selected["light_type"])
                light_type = st.selectbox(
                    "Light Type", type_options,
                    index=type_options.index(selected["light_type"]),
                    key=f"upd_light_type_{selected_id}")
                description = st.text_input(
                    "Location Description",
                    value=selected["location_description"],
                    key=f"upd_light_desc_{selected_id}")
                status = st.selectbox(
                    "Status", LIGHT_STATUSES,
                    index=LIGHT_STATUSES.index(selected["status"]),
                    key=f"upd_light_status_{selected_id}")
                if st.button("Update Streetlight"):
                    if not description.strip():
                        st.warning("Location description is required.")
                    else:
                        ops.update_streetlight(
                            selected_id, light_type, description.strip(), status)
                        success_and_refresh("Streetlight updated successfully.")
            else:
                st.info("No streetlights available.")
        except mysql.connector.Error as error:
            show_error(error)

    with tab4:
        try:
            lights = ops.get_streetlights()
            if lights:
                selected_id = st.selectbox(
                    "Light ID to delete", [row["light_id"] for row in lights],
                    key="del_light_id",
                )
                if st.button("Delete Streetlight"):
                    ops.delete_streetlight(selected_id)
                    success_and_refresh("Streetlight deleted successfully.")
                st.caption("Delete its complaint records first if any exist.")
            else:
                st.info("No streetlights available.")
        except mysql.connector.Error as error:
            show_error(error)


# ---------------------------------------------------------------
# Complaint management
# ---------------------------------------------------------------
elif menu == "Complaint Management":
    st.header("Complaint Management")
    tab1, tab2, tab3, tab4 = st.tabs(
        ["Add Complaint", "View Complaints",
         "Update Complaint", "Delete Complaint"]
    )

    with tab1:
        try:
            lights = ops.get_light_options()
            if lights:
                light_map = {row["pole_number"]: row["light_id"] for row in lights}
                with st.form(form_key("add_complaint_form")):
                    pole_number = st.selectbox(
                        "Streetlight Pole", list(light_map.keys()))
                    reported_by = st.text_input("Reported By")
                    phone = st.text_input("Phone Number")
                    issue_description = st.text_area("Issue Description")
                    reported_date = st.date_input("Reported Date")
                    submitted = st.form_submit_button("Register Complaint")

                if submitted:
                    if not reported_by.strip():
                        st.warning("Reporter name is required.")
                    elif len(phone) != 10 or not phone.isdigit():
                        st.warning("Enter a valid 10-digit phone number.")
                    elif not issue_description.strip():
                        st.warning("Issue description is required.")
                    else:
                        ops.add_complaint(
                            light_map[pole_number], reported_by.strip(),
                            phone, issue_description.strip(), reported_date,
                        )
                        success_and_refresh("Complaint registered successfully.")
            else:
                st.warning("Add a streetlight before registering a complaint.")
        except mysql.connector.Error as error:
            show_error(error)

    with tab2:
        try:
            complaints = ops.get_complaints()
            show_data(complaints)
            show_csv_button(complaints, "Download Complaints CSV",
                            "complaints.csv")
        except mysql.connector.Error as error:
            show_error(error)

    with tab3:
        try:
            complaints = ops.get_complaints()
            if complaints:
                selected_id = st.selectbox(
                    "Select Complaint ID",
                    [row["complaint_id"] for row in complaints],
                    key="upd_complaint_id",
                )
                selected = next(
                    r for r in complaints if r["complaint_id"] == selected_id)
                status = st.selectbox(
                    "Complaint Status", COMPLAINT_STATUSES,
                    index=COMPLAINT_STATUSES.index(selected["status"]),
                    key=f"upd_complaint_status_{selected_id}")
                if st.button("Update Complaint"):
                    ops.update_complaint(selected_id, status)
                    success_and_refresh("Complaint updated successfully.")
            else:
                st.info("No complaints available.")
        except mysql.connector.Error as error:
            show_error(error)

    with tab4:
        try:
            complaints = ops.get_complaints()
            if complaints:
                selected_id = st.selectbox(
                    "Complaint ID to delete",
                    [row["complaint_id"] for row in complaints],
                    key="del_complaint_id",
                )
                if st.button("Delete Complaint"):
                    ops.delete_complaint(selected_id)
                    success_and_refresh("Complaint deleted successfully.")
            else:
                st.info("No complaints available.")
        except mysql.connector.Error as error:
            show_error(error)
