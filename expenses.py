from db_connection import get_connection


# 1. Display Categories
def show_categories():

    conn = get_connection()

    if conn is None:
        print("Database connection failed!")
        return

    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories")
        categories = cursor.fetchall()

        print("\n===== EXPENSE CATEGORIES =====")

        for category in categories:
            print(category[0], "-", category[1])

    except Exception as e:
        print("Error:", e)

    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


# 2. Add Expense
def add_expense():

    print("\n===== ADD TRAVEL EXPENSE =====")

    show_categories()

    try:
        trip_id = int(input("\nEnter Trip ID: "))
        category_id = int(input("Enter Category ID: "))
        expense_date = input("Enter Expense Date (YYYY-MM-DD): ")
        description = input("Enter Description: ")
        amount = float(input("Enter Amount: "))
        payment_mode = input("Enter Payment Mode (Cash/UPI/Card): ")

        if amount <= 0:
            print("Amount must be greater than zero!")
            return

    except ValueError:
        print("Please enter valid numeric values!")
        return

    conn = get_connection()

    if conn is None:
        print("Database connection failed!")
        return

    cursor = conn.cursor()

    query = """
        INSERT INTO expenses
        (trip_id, category_id, expense_date,
         description, amount, payment_mode)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    values = (
        trip_id,
        category_id,
        expense_date,
        description,
        amount,
        payment_mode
    )

    try:
        cursor.execute(query, values)
        conn.commit()
        print("\nExpense Added Successfully!")

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# 3. View All Expenses
def view_expenses():

    conn = get_connection()

    if conn is None:
        print("Database connection failed!")
        return

    cursor = conn.cursor()

    query = """
        SELECT
            e.expense_id,
            t.trip_name,
            c.category_name,
            e.expense_date,
            e.description,
            e.amount,
            e.payment_mode
        FROM expenses e
        JOIN trips t
            ON e.trip_id = t.trip_id
        JOIN categories c
            ON e.category_id = c.category_id
        ORDER BY e.expense_date DESC
    """

    try:
        cursor.execute(query)
        records = cursor.fetchall()

        print("\n========== ALL EXPENSES ==========")

        if not records:
            print("No Expenses Found!")
        else:
            for row in records:
                print(row)

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# 4. Delete Expense
def delete_expense():

    print("\n===== DELETE EXPENSE =====")

    try:
        expense_id = int(input("Enter Expense ID: "))
    except ValueError:
        print("Please enter a valid Expense ID!")
        return

    conn = get_connection()

    if conn is None:
        print("Database connection failed!")
        return

    cursor = conn.cursor()

    query = """
        DELETE FROM expenses
        WHERE expense_id = %s
    """

    try:
        cursor.execute(query, (expense_id,))
        conn.commit()

        if cursor.rowcount > 0:
            print("Expense Deleted Successfully!")
        else:
            print("Expense ID Not Found!")

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# 5. Main Menu
if __name__ == "__main__":

    while True:

        print("\n===== TRAVEL EXPENSE MANAGER =====")
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Delete Expense")
        print("4. Exit")

        choice = input("Enter Your Choice: ")

        if choice == "1":
            add_expense()

        elif choice == "2":
            view_expenses()

        elif choice == "3":
            delete_expense()

        elif choice == "4":
            print("Thank You!")
            break

        else:
            print("Invalid Choice!")