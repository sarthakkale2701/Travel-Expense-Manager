
from db_connection import get_connection


# 1. Category-wise Expense Report
def category_report():

    conn = get_connection()

    if conn is None:
        print("Database connection failed!")
        return

    cursor = conn.cursor()

    query = """
        SELECT c.category_name, SUM(e.amount)
        FROM expenses e
        JOIN categories c
        ON e.category_id = c.category_id
        GROUP BY c.category_name
        ORDER BY SUM(e.amount) DESC
    """

    try:
        cursor.execute(query)
        records = cursor.fetchall()

        print("\n===== CATEGORY-WISE REPORT =====")

        if not records:
            print("No Records Found!")
        else:
            for row in records:
                print(row[0], ":", row[1])

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# 2. Trip-wise Expense Report
def trip_report():

    conn = get_connection()

    if conn is None:
        print("Database connection failed!")
        return

    cursor = conn.cursor()

    query = """
        SELECT
            t.trip_name,
            t.destination,
            t.budget,
            COALESCE(SUM(e.amount), 0)
        FROM trips t
        LEFT JOIN expenses e
        ON t.trip_id = e.trip_id
        GROUP BY
            t.trip_id,
            t.trip_name,
            t.destination,
            t.budget
    """

    try:
        cursor.execute(query)
        records = cursor.fetchall()

        print("\n===== TRIP-WISE REPORT =====")

        for row in records:
            print("\nTrip:", row[0])
            print("Destination:", row[1])
            print("Budget:", row[2])
            print("Total Expense:", row[3])
            print("Remaining Budget:", float(row[2]) - float(row[3]))

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# 3. Monthly Expense Report
def monthly_report():

    conn = get_connection()

    if conn is None:
        print("Database connection failed!")
        return

    cursor = conn.cursor()

    query = """
        SELECT
            DATE_FORMAT(expense_date, '%Y-%m') AS month,
            SUM(amount) AS total_expense
        FROM expenses
        GROUP BY DATE_FORMAT(expense_date, '%Y-%m')
        ORDER BY month
    """

    try:
        cursor.execute(query)
        records = cursor.fetchall()

        print("\n===== MONTHLY EXPENSE REPORT =====")

        if not records:
            print("No Records Found!")
        else:
            for row in records:
                print("Month:", row[0], "| Total Expense:", row[1])

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# 4. Payment Mode Report
def payment_report():

    conn = get_connection()

    if conn is None:
        print("Database connection failed!")
        return

    cursor = conn.cursor()

    query = """
        SELECT
            payment_mode,
            COUNT(*) AS total_transactions,
            SUM(amount) AS total_amount
        FROM expenses
        GROUP BY payment_mode
        ORDER BY total_amount DESC
    """

    try:
        cursor.execute(query)
        records = cursor.fetchall()

        print("\n===== PAYMENT MODE REPORT =====")

        if not records:
            print("No Records Found!")
        else:
            for row in records:
                print("\nPayment Mode:", row[0])
                print("Transactions:", row[1])
                print("Total Amount:", row[2])

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# 5. Main Menu
if __name__ == "__main__":

    while True:

        print("\n===== EXPENSE REPORT MENU =====")
        print("1. Category-wise Report")
        print("2. Trip-wise Report")
        print("3. Monthly Expense Report")
        print("4. Payment Mode Report")
        print("5. Exit")

        choice = input("Enter Your Choice: ")

        if choice == "1":
            category_report()

        elif choice == "2":
            trip_report()

        elif choice == "3":
            monthly_report()

        elif choice == "4":
            payment_report()

        elif choice == "5":
            print("Thank You!")
            break

        else:
            print("Invalid Choice!")
