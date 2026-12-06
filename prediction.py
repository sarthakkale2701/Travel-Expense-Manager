
from db_connection import get_connection


def predict_expense(trip_id):

    conn = get_connection()

    if conn is None:
        print("Database connection failed!")
        return

    cursor = conn.cursor()

    query = """
        SELECT
            t.trip_name,
            t.budget,
            t.start_date,
            t.end_date,
            COALESCE(SUM(e.amount), 0) AS total_expense
        FROM trips t
        LEFT JOIN expenses e
        ON t.trip_id = e.trip_id
        WHERE t.trip_id = %s
        GROUP BY
            t.trip_id,
            t.trip_name,
            t.budget,
            t.start_date,
            t.end_date
    """

    try:
        cursor.execute(query, (trip_id,))
        result = cursor.fetchone()

        if result is None:
            print("Trip Not Found!")
            return

        trip_name, budget, start_date, end_date, total_expense = result

        print("\n===== BUDGET PREDICTION =====")
        print("Trip Name:", trip_name)
        print("Total Budget:", budget)
        print("Current Expense:", total_expense)

        if budget is None or budget <= 0:
            print("Please set a valid trip budget.")
            return

        remaining = budget - total_expense

        print("Remaining Budget:", remaining)

        # Budget Alert
        if total_expense >= budget:
            print("ALERT: Budget Exceeded!")

        elif total_expense >= budget * 0.80:
            print("WARNING: 80% Budget Used!")

        else:
            print("Budget Status: Under Control")

        # Prediction based on elapsed days
        from datetime import date

        today = date.today()

        total_days = (end_date - start_date).days + 1

        elapsed_days = (today - start_date).days + 1
        elapsed_days = max(1, min(elapsed_days, total_days))

        if total_days > 0:
            predicted = (total_expense / elapsed_days) * total_days

            print("Predicted Total Expense:", round(predicted, 2))

            if predicted > budget:
                print("Prediction Alert: Spending may exceed budget!")
            else:
                print("Prediction Status: Within Budget")

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":

    trip_id = int(input("Enter Trip ID: "))

    predict_expense(trip_id)
