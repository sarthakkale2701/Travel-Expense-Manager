from auth import register_user, login_user
from io import BytesIO
from datetime import date

import streamlit as st
import pandas as pd
import plotly.express as px

from db_connection import get_connection


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Travel Expense Manager",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>

/* Main Background */
.stApp {
    background-color: #f3f6fb;
}

/* Main Container */
.block-container {
    padding-top: 1.8rem;
    padding-bottom: 2rem;
}

/* Main Heading */
h1 {
    color: #17365D !important;
    font-size: 34px !important;
    font-weight: 800 !important;
}

/* Sub Headings */
h2, h3 {
    color: #17365D !important;
    font-weight: 700 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102A43, #243B55);
}

section[data-testid="stSidebar"] * {
    color: white;
}

/* Sidebar Title */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2 {
    color: white !important;
}

/* Sidebar Navigation */
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background-color: rgba(255,255,255,0.08);
    padding: 11px 14px;
    border-radius: 9px;
    margin-bottom: 8px;
    transition: 0.2s;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background-color: #2878B5;
}

/* Metric Cards */
div[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 3px 12px rgba(0,0,0,0.05);
}

/* Metric Label */
div[data-testid="stMetricLabel"] {
    color: #64748b;
    font-weight: 600;
}

/* Metric Value */
div[data-testid="stMetricValue"] {
    color: #17365D;
    font-weight: 800;
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(90deg, #1769AA, #2878B5);
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 20px;
    font-weight: 700;
    transition: 0.2s;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #102A43;
    color: white;
    border: none;
}

/* Download Buttons */
.stDownloadButton > button {
    background-color: #16865c;
    color: white;
    border-radius: 9px;
    border: none;
    font-weight: 600;
}

/* Forms */
div[data-testid="stForm"] {
    background-color: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

/* Input Fields */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    border-radius: 8px;
    border: 1px solid #cbd5e1;
}

/* Tables */
div[data-testid="stDataFrame"] {
    background-color: white;
    border-radius: 12px;
}

/* Tabs */
button[data-baseweb="tab"] {
    font-weight: 700;
    color: #17365D;
}

/* Alerts */
div[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Progress */
div[data-testid="stProgressBar"] > div > div {
    background-color: #16865c;
}

/* Divider */
hr {
    border-color: #dbe4ee;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# DATABASE FUNCTIONS
# =====================================================

def get_data(query, params=None):

    conn = get_connection()

    if conn is None:
        return pd.DataFrame()

    try:
        return pd.read_sql(query, conn, params=params)

    except Exception as e:
        st.error(f"Database Error: {e}")
        return pd.DataFrame()

    finally:
        conn.close()


def execute_query(query, values):

    conn = get_connection()

    if conn is None:
        return False

    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute(query, values)
        conn.commit()
        return True

    except Exception as e:
        st.error(f"Database Error: {e}")
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()


# Login Session
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None


# Login / Registration Page
if not st.session_state.logged_in:

    st.title("✈️ Travel Expense Manager")

    page = st.radio(
        "Select Option",
        ["Login", "Register"],
        horizontal=True
    )

    if page == "Register":

        st.subheader("Create New Account")

        with st.form("register_form"):

            full_name = st.text_input("Full Name")
            email = st.text_input("Email")
            password = st.text_input(
                "Password",
                type="password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            submit = st.form_submit_button(
                "Register",
                use_container_width=True
            )

            if submit:

                if not full_name or not email or not password:
                    st.error("Please fill all fields.")

                elif password != confirm_password:
                    st.error("Passwords do not match.")

                elif len(password) < 8:
                    st.error("Password must be at least 8 characters.")

                else:
                    success, message = register_user(
                        full_name,
                        email,
                        password
                    )

                    if success:
                        st.success(message)
                        st.info("Now select Login and sign in.")
                    else:
                        st.error(message)

    else:

        st.subheader("Welcome Back")

        with st.form("login_form"):

            email = st.text_input("Email")
            password = st.text_input(
                "Password",
                type="password"
            )

            submit = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submit:

                user = login_user(email, password)

                if user:
                    st.session_state.logged_in = True
                    st.session_state.user = user
                    st.rerun()

                else:
                    st.error("Invalid email or password.")

    st.stop()


# Logged-in User Details

st.sidebar.markdown(
    f"""
    <div style="
        background-color: #FDE68A;
        color: #1E293B;
        padding: 18px;
        border-radius: 12px;
        font-size: 17px;
        font-weight: bold;
        margin-bottom: 15px;
    ">
        👋 Welcome, {st.session_state.user['full_name']}
    </div>
    """,
    unsafe_allow_html=True
)


if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.user = None
    st.rerun()

# =====================================================
# HEADER
# =====================================================

st.title("✈️ Travel Expense Manager")

st.caption(
    "Manage your trips, expenses, budgets and vehicle mileage in one place."
)

st.divider()


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("✈️ Travel Manager")

st.sidebar.caption("Your Personal Travel Finance Dashboard")

st.sidebar.divider()

menu = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Add Trip",
        "Add Expense",
        "View Expenses",
        "Update Expense",
        "Delete Expense",
        "Mileage Tracking"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Travel Expense Manager | Python + MySQL")


# =====================================================
# 1. DASHBOARD
# =====================================================

if menu == "Dashboard":

    st.subheader("📊 Dashboard Overview")

    trips = get_data("SELECT * FROM trips")

    expenses = get_data("""
        SELECT
            e.*,
            t.trip_name,
            c.category_name
        FROM expenses e
        JOIN trips t ON e.trip_id = t.trip_id
        JOIN categories c ON e.category_id = c.category_id
    """)

    total_trips = len(trips)

    total_expense = (
        expenses["amount"].sum()
        if not expenses.empty else 0
    )

    total_budget = (
        trips["budget"].fillna(0).sum()
        if not trips.empty else 0
    )

    remaining = total_budget - total_expense

    # KPI CARDS

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "✈️ Total Trips",
        total_trips
    )

    c2.metric(
        "💰 Total Expense",
        f"₹{total_expense:,.2f}"
    )

    c3.metric(
        "🎯 Total Budget",
        f"₹{total_budget:,.2f}"
    )

    c4.metric(
        "💵 Remaining Budget",
        f"₹{remaining:,.2f}"
    )

    st.divider()

    # BUDGET ALERTS

    st.subheader("🚨 Trip Budget Alerts")

    if not trips.empty:

        for row in trips.itertuples():

            spent = 0

            if not expenses.empty:

                trip_expenses = expenses[
                    expenses["trip_id"] == row.trip_id
                ]

                spent = trip_expenses["amount"].sum()

            budget = float(row.budget or 0)

            if budget > 0:

                percentage = spent / budget

                st.write(f"**{row.trip_name}**")

                st.progress(
                    min(max(float(percentage), 0.0), 1.0)
                )

                st.caption(
                    f"Spent: ₹{spent:,.2f} / Budget: ₹{budget:,.2f}"
                )

                if percentage >= 1:
                    st.error("Budget Exceeded!")

                elif percentage >= 0.8:
                    st.warning("Warning! 80% of budget used.")

                else:
                    st.success("Budget is under control.")

            else:
                st.info(f"{row.trip_name}: Budget not set.")

    else:
        st.info("No trips available. Add your first trip.")

    st.divider()

    # EXPENSE PREDICTION

    st.subheader("🔮 Expense Prediction")

    if not trips.empty:

        trip_options = {
            f"{row.trip_name} (ID: {row.trip_id})": row.trip_id
            for row in trips.itertuples()
        }

        selected_trip = st.selectbox(
            "Select Trip for Prediction",
            list(trip_options.keys())
        )

        trip_id = trip_options[selected_trip]

        selected_trip_data = trips[
            trips["trip_id"] == trip_id
        ].iloc[0]

        start_date = pd.to_datetime(
            selected_trip_data["start_date"]
        )

        end_date = pd.to_datetime(
            selected_trip_data["end_date"]
        )

        budget = float(
            selected_trip_data["budget"] or 0
        )

        spent = 0

        if not expenses.empty:

            trip_expenses = expenses[
                expenses["trip_id"] == trip_id
            ]

            spent = trip_expenses["amount"].sum()

        if pd.notna(start_date) and pd.notna(end_date):

            today = pd.Timestamp(date.today())

            total_days = (end_date - start_date).days + 1

            elapsed_days = (today - start_date).days + 1

            elapsed_days = max(
                1,
                min(elapsed_days, total_days)
            )

            daily_average = spent / elapsed_days

            predicted_expense = daily_average * total_days

            p1, p2, p3 = st.columns(3)

            p1.metric(
                "Current Expense",
                f"₹{spent:,.2f}"
            )

            p2.metric(
                "Average Daily Expense",
                f"₹{daily_average:,.2f}"
            )

            p3.metric(
                "Predicted Total Expense",
                f"₹{predicted_expense:,.2f}"
            )

            if budget > 0 and predicted_expense > budget:
                st.error(
                    "Prediction: Your trip may exceed the budget!"
                )

            elif budget > 0:
                st.success(
                    "Prediction: Your trip may stay within budget."
                )

            st.caption(
                "Prediction is based on average daily spending. "
                "It is an estimate, not a machine learning model."
            )

    else:
        st.info("Add a trip to see expense prediction.")

    st.divider()

    # CATEGORY AND TRIP CHARTS

    if not expenses.empty:

        st.subheader("📈 Expense Analytics")

        chart1, chart2 = st.columns(2)

        with chart1:

            category_data = expenses.groupby(
                "category_name"
            )["amount"].sum().reset_index()

            category_fig = px.pie(
                category_data,
                names="category_name",
                values="amount",
                title="Category-wise Expense",
                hole=0.45
            )

            st.plotly_chart(
                category_fig,
                use_container_width=True
            )

        with chart2:

            trip_data = expenses.groupby(
                "trip_name"
            )["amount"].sum().reset_index()

            trip_fig = px.bar(
                trip_data,
                x="trip_name",
                y="amount",
                title="Trip-wise Expense",
                text_auto=".2s"
            )

            st.plotly_chart(
                trip_fig,
                use_container_width=True
            )

    else:
        st.info("No expenses available for charts.")

    st.divider()

    # MONTHLY EXPENSE ANALYSIS

    st.subheader("📅 Monthly Expense Analysis")

    monthly_query = """
        SELECT
            DATE_FORMAT(expense_date, '%Y-%m') AS month,
            SUM(amount) AS total_expense
        FROM expenses
        GROUP BY DATE_FORMAT(expense_date, '%Y-%m')
        ORDER BY month
    """

    monthly_df = get_data(monthly_query)

    if not monthly_df.empty:

        monthly_fig = px.line(
            monthly_df,
            x="month",
            y="total_expense",
            title="Monthly Expense Trend",
            markers=True
        )

        st.plotly_chart(
            monthly_fig,
            use_container_width=True
        )

    else:
        st.info("No monthly expense data available.")

    st.divider()

    # PAYMENT MODE ANALYSIS

    st.subheader("💳 Payment Mode Analysis")

    payment_query = """
        SELECT
            payment_mode,
            SUM(amount) AS total_amount
        FROM expenses
        GROUP BY payment_mode
        ORDER BY total_amount DESC
    """

    payment_df = get_data(payment_query)

    if not payment_df.empty:

        payment_fig = px.pie(
            payment_df,
            names="payment_mode",
            values="total_amount",
            title="Payment Mode Distribution",
            hole=0.45
        )

        st.plotly_chart(
            payment_fig,
            use_container_width=True
        )

    else:
        st.info("No payment data available.")

    st.divider()

    # BUDGET VS ACTUAL EXPENSE

    st.subheader("📊 Trip Budget vs Actual Expense")

    budget_data = get_data("""
        SELECT
            t.trip_name,
            t.budget,
            COALESCE(SUM(e.amount), 0) AS actual_expense
        FROM trips t
        LEFT JOIN expenses e
            ON t.trip_id = e.trip_id
        GROUP BY t.trip_id, t.trip_name, t.budget
    """)

    if not budget_data.empty:

        budget_chart = budget_data.melt(
            id_vars="trip_name",
            value_vars=["budget", "actual_expense"],
            var_name="Expense Type",
            value_name="Amount"
        )

        budget_fig = px.bar(
            budget_chart,
            x="trip_name",
            y="Amount",
            color="Expense Type",
            barmode="group",
            title="Trip Budget vs Actual Expense"
        )

        st.plotly_chart(
            budget_fig,
            use_container_width=True
        )

    else:
        st.info("No trip budget data available.")


# =====================================================
# 2. ADD TRIP
# =====================================================

elif menu == "Add Trip":

    st.subheader("🌍 Add New Trip")

    st.caption("Enter your trip details and set your travel budget.")

    with st.form("trip_form"):

        trip_name = st.text_input(
            "Trip Name",
            placeholder="Example: Goa Trip"
        )

        destination = st.text_input(
            "Destination",
            placeholder="Example: Goa"
        )

        c1, c2 = st.columns(2)

        start_date = c1.date_input("Start Date")

        end_date = c2.date_input("End Date")

        budget = st.number_input(
            "Trip Budget (₹)",
            min_value=0.0,
            step=500.0
        )

        submit = st.form_submit_button(
            "➕ Add Trip",
            use_container_width=True
        )

        if submit:

            if not trip_name.strip() or not destination.strip():

                st.error("Enter Trip Name and Destination!")

            elif end_date < start_date:

                st.error("End Date cannot be before Start Date!")

            else:

                query = """
                    INSERT INTO trips
                    (
                        trip_name,
                        destination,
                        start_date,
                        end_date,
                        budget
                    )
                    VALUES (%s, %s, %s, %s, %s)
                """

                success = execute_query(
                    query,
                    (
                        trip_name.strip(),
                        destination.strip(),
                        start_date,
                        end_date,
                        budget
                    )
                )

                if success:
                    st.success("Trip Added Successfully!")
                    st.balloons()


# =====================================================
# 3. ADD EXPENSE
# =====================================================

elif menu == "Add Expense":

    st.subheader("💰 Add New Expense")

    st.caption("Record your travel expenses.")

    trips = get_data(
        "SELECT * FROM trips ORDER BY trip_id DESC"
    )

    categories = get_data(
        "SELECT * FROM categories ORDER BY category_id"
    )

    if trips.empty or categories.empty:

        st.warning(
            "Please add a Trip and Categories first."
        )

    else:

        trip_options = {
            f"{row.trip_name} (ID: {row.trip_id})": row.trip_id
            for row in trips.itertuples()
        }

        category_options = {
            row.category_name: row.category_id
            for row in categories.itertuples()
        }

        with st.form("expense_form"):

            selected_trip = st.selectbox(
                "Select Trip",
                list(trip_options.keys())
            )

            selected_category = st.selectbox(
                "Select Category",
                list(category_options.keys())
            )

            expense_date = st.date_input(
                "Expense Date",
                value=date.today()
            )

            description = st.text_input(
                "Description",
                placeholder="Example: Hotel booking, Lunch"
            )

            amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                step=100.0
            )

            payment_mode = st.selectbox(
                "Payment Mode",
                ["Cash", "UPI", "Card"]
            )

            submit = st.form_submit_button(
                "💾 Save Expense",
                use_container_width=True
            )

            if submit:

                query = """
                    INSERT INTO expenses
                    (
                        trip_id,
                        category_id,
                        expense_date,
                        description,
                        amount,
                        payment_mode
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                """

                success = execute_query(
                    query,
                    (
                        trip_options[selected_trip],
                        category_options[selected_category],
                        expense_date,
                        description,
                        amount,
                        payment_mode
                    )
                )

                if success:
                    st.success("Expense Added Successfully!")
                    st.balloons()


# =====================================================
# 4. VIEW EXPENSES
# =====================================================

elif menu == "View Expenses":

    st.subheader("📋 View and Filter Expenses")

    expenses = get_data("""
        SELECT
            e.expense_id,
            t.trip_name,
            c.category_name,
            e.expense_date,
            e.description,
            e.amount,
            e.payment_mode
        FROM expenses e
        JOIN trips t ON e.trip_id = t.trip_id
        JOIN categories c ON e.category_id = c.category_id
        ORDER BY e.expense_date DESC
    """)

    if expenses.empty:

        st.info("No Expenses Available.")

    else:

        st.subheader("🔎 Filter Expenses")

        c1, c2, c3 = st.columns(3)

        trip_filter = c1.selectbox(
            "Select Trip",
            ["All"] + expenses["trip_name"].dropna().unique().tolist()
        )

        category_filter = c2.selectbox(
            "Select Category",
            ["All"] + expenses["category_name"].dropna().unique().tolist()
        )

        payment_filter = c3.selectbox(
            "Payment Mode",
            ["All"] + expenses["payment_mode"].dropna().unique().tolist()
        )

        filtered_expenses = expenses.copy()

        if trip_filter != "All":

            filtered_expenses = filtered_expenses[
                filtered_expenses["trip_name"] == trip_filter
            ]

        if category_filter != "All":

            filtered_expenses = filtered_expenses[
                filtered_expenses["category_name"] == category_filter
            ]

        if payment_filter != "All":

            filtered_expenses = filtered_expenses[
                filtered_expenses["payment_mode"] == payment_filter
            ]

        st.divider()

        st.subheader("📊 Expense Summary")

        total = filtered_expenses["amount"].sum()

        c1, c2 = st.columns(2)

        c1.metric(
            "Total Transactions",
            len(filtered_expenses)
        )

        c2.metric(
            "Total Amount",
            f"₹{total:,.2f}"
        )

        st.subheader("Expense Records")

        st.dataframe(
            filtered_expenses,
            use_container_width=True,
            hide_index=True
        )

        # CSV DOWNLOAD

        csv_data = filtered_expenses.to_csv(
            index=False
        ).encode("utf-8")

        # EXCEL DOWNLOAD

        output = BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:

            filtered_expenses.to_excel(
                writer,
                index=False,
                sheet_name="Expenses"
            )

        d1, d2 = st.columns(2)

        d1.download_button(
            "📥 Download CSV",
            data=csv_data,
            file_name="travel_expenses.csv",
            mime="text/csv",
            use_container_width=True
        )

        d2.download_button(
            "📥 Download Excel",
            data=output.getvalue(),
            file_name="travel_expenses.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )


# =====================================================
# 5. UPDATE EXPENSE
# =====================================================

elif menu == "Update Expense":

    st.subheader("✏️ Update Travel Expense")

    expenses = get_data("""
        SELECT
            expense_id,
            trip_id,
            category_id,
            expense_date,
            description,
            amount,
            payment_mode
        FROM expenses
        ORDER BY expense_id DESC
    """)

    trips = get_data(
        "SELECT trip_id, trip_name FROM trips"
    )

    categories = get_data(
        "SELECT category_id, category_name FROM categories"
    )

    if expenses.empty:

        st.info("No Expenses Available.")

    elif trips.empty or categories.empty:

        st.warning("Trips or Categories are not available.")

    else:

        selected_id = st.selectbox(
            "Select Expense ID",
            expenses["expense_id"].tolist()
        )

        selected_expense = expenses[
            expenses["expense_id"] == selected_id
        ].iloc[0]

        trip_options = {
            row.trip_name: row.trip_id
            for row in trips.itertuples()
        }

        category_options = {
            row.category_name: row.category_id
            for row in categories.itertuples()
        }

        current_trip = trips.loc[
            trips["trip_id"] == selected_expense["trip_id"],
            "trip_name"
        ].iloc[0]

        current_category = categories.loc[
            categories["category_id"] == selected_expense["category_id"],
            "category_name"
        ].iloc[0]

        expense_date_value = pd.to_datetime(
            selected_expense["expense_date"]
        ).date()

        with st.form("update_expense_form"):

            selected_trip = st.selectbox(
                "Trip",
                list(trip_options.keys()),
                index=list(trip_options.keys()).index(current_trip)
            )

            selected_category = st.selectbox(
                "Category",
                list(category_options.keys()),
                index=list(category_options.keys()).index(current_category)
            )

            expense_date = st.date_input(
                "Expense Date",
                value=expense_date_value
            )

            description = st.text_input(
                "Description",
                value=str(selected_expense["description"] or "")
            )

            amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=max(0.01, float(selected_expense["amount"])),
                step=100.0
            )

            payment_modes = ["Cash", "UPI", "Card"]

            old_payment = selected_expense["payment_mode"]

            payment_index = (
                payment_modes.index(old_payment)
                if old_payment in payment_modes else 0
            )

            payment_mode = st.selectbox(
                "Payment Mode",
                payment_modes,
                index=payment_index
            )

            submit = st.form_submit_button(
                "✏️ Update Expense",
                use_container_width=True
            )

            if submit:

                query = """
                    UPDATE expenses
                    SET
                        trip_id = %s,
                        category_id = %s,
                        expense_date = %s,
                        description = %s,
                        amount = %s,
                        payment_mode = %s
                    WHERE expense_id = %s
                """

                success = execute_query(
                    query,
                    (
                        trip_options[selected_trip],
                        category_options[selected_category],
                        expense_date,
                        description,
                        amount,
                        payment_mode,
                        int(selected_id)
                    )
                )

                if success:
                    st.success("Expense Updated Successfully!")
                    st.rerun()


# =====================================================
# 6. DELETE EXPENSE
# =====================================================

elif menu == "Delete Expense":

    st.subheader("🗑️ Delete Expense")

    st.caption("Select an expense record to delete.")

    expenses = get_data("""
        SELECT
            expense_id,
            description,
            amount,
            payment_mode
        FROM expenses
        ORDER BY expense_id DESC
    """)

    if expenses.empty:

        st.info("No Expenses Available.")

    else:

        expense_options = {
            (
                f"ID: {row.expense_id} | "
                f"{row.description} | "
                f"₹{row.amount:,.2f}"
            ): row.expense_id
            for row in expenses.itertuples()
        }

        selected_expense = st.selectbox(
            "Select Expense",
            list(expense_options.keys())
        )

        st.warning(
            "Please verify the selected record before deleting."
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this expense."
        )

        if st.button(
            "🗑️ Delete Selected Expense",
            use_container_width=True
        ):

            if not confirm_delete:

                st.error("Please confirm before deleting.")

            else:

                success = execute_query(
                    "DELETE FROM expenses WHERE expense_id = %s",
                    (int(expense_options[selected_expense]),)
                )

                if success:
                    st.success("Expense Deleted Successfully!")
                    st.rerun()


# =====================================================
# 7. MILEAGE TRACKING
# =====================================================

elif menu == "Mileage Tracking":

    st.subheader("🚗 Mileage Tracking & Fuel Calculator")

    trips = get_data(
        "SELECT * FROM trips ORDER BY trip_id DESC"
    )

    if trips.empty:

        st.warning("Please add a Trip first.")

    else:

        trip_options = {
            f"{row.trip_name} (ID: {row.trip_id})": row.trip_id
            for row in trips.itertuples()
        }

        tab1, tab2 = st.tabs([
            "➕ Add Mileage",
            "📊 View Mileage"
        ])

        # ADD MILEAGE

        with tab1:

            st.subheader("Add Vehicle Details")

            with st.form("mileage_form"):

                selected_trip = st.selectbox(
                    "Select Trip",
                    list(trip_options.keys())
                )

                travel_date = st.date_input(
                    "Travel Date",
                    value=date.today()
                )

                vehicle_name = st.text_input(
                    "Vehicle Name",
                    placeholder="Example: Honda City"
                )

                c1, c2 = st.columns(2)

                start_km = c1.number_input(
                    "Starting KM",
                    min_value=0.0,
                    step=1.0
                )

                end_km = c2.number_input(
                    "Ending KM",
                    min_value=0.0,
                    step=1.0
                )

                c3, c4 = st.columns(2)

                fuel_litres = c3.number_input(
                    "Fuel Used (Litres)",
                    min_value=0.0,
                    step=1.0
                )

                fuel_cost = c4.number_input(
                    "Fuel Cost (₹)",
                    min_value=0.0,
                    step=100.0
                )

                submit = st.form_submit_button(
                    "💾 Save Mileage",
                    use_container_width=True
                )

                if submit:

                    if not vehicle_name.strip():

                        st.error("Enter Vehicle Name!")

                    elif end_km <= start_km:

                        st.error(
                            "Ending KM must be greater than Starting KM!"
                        )

                    else:

                        query = """
                            INSERT INTO mileage
                            (
                                trip_id,
                                travel_date,
                                vehicle_name,
                                start_km,
                                end_km,
                                fuel_litres,
                                fuel_cost
                            )
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """

                        success = execute_query(
                            query,
                            (
                                trip_options[selected_trip],
                                travel_date,
                                vehicle_name.strip(),
                                start_km,
                                end_km,
                                fuel_litres,
                                fuel_cost
                            )
                        )

                        if success:
                            st.success("Mileage Added Successfully!")
                            st.rerun()

        # VIEW MILEAGE

        with tab2:

            st.subheader("Mileage Report")

            mileage_data = get_data("""
                SELECT
                    m.mileage_id,
                    t.trip_name,
                    m.travel_date,
                    m.vehicle_name,
                    m.start_km,
                    m.end_km,
                    (m.end_km - m.start_km) AS distance,
                    m.fuel_litres,
                    m.fuel_cost
                FROM mileage m
                JOIN trips t
                    ON m.trip_id = t.trip_id
                ORDER BY m.travel_date DESC
            """)

            if not mileage_data.empty:

                total_distance = mileage_data["distance"].sum()

                total_fuel = mileage_data["fuel_litres"].sum()

                total_fuel_cost = mileage_data["fuel_cost"].sum()

                average_mileage = (
                    total_distance / total_fuel
                    if total_fuel > 0 else 0
                )

                cost_per_km = (
                    total_fuel_cost / total_distance
                    if total_distance > 0 else 0
                )

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Total Distance",
                    f"{total_distance:,.2f} KM"
                )

                c2.metric(
                    "Total Fuel",
                    f"{total_fuel:,.2f} L"
                )

                c3.metric(
                    "Fuel Cost",
                    f"₹{total_fuel_cost:,.2f}"
                )

                c4.metric(
                    "Average Mileage",
                    f"{average_mileage:.2f} KM/L"
                )

                st.metric(
                    "Fuel Cost Per KM",
                    f"₹{cost_per_km:.2f}"
                )

                st.divider()

                st.subheader("Mileage Records")

                st.dataframe(
                    mileage_data,
                    use_container_width=True,
                    hide_index=True
                )

                mileage_fig = px.bar(
                    mileage_data,
                    x="travel_date",
                    y="distance",
                    color="vehicle_name",
                    title="Date-wise Travel Distance",
                    text_auto=".2s"
                )

                st.plotly_chart(
                    mileage_fig,
                    use_container_width=True
                )

            else:

                st.info("No Mileage Records Available.")


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        color:#64748b;
        padding:15px;
        font-size:13px;
    ">
        ✈️ Travel Expense Manager |
        Built with Python, Streamlit, MySQL and Plotly
    </div>
    """,
    unsafe_allow_html=True
)
