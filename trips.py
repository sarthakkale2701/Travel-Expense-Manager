
from db_connection import get_connection


# Add New Trip
def add_trip():

    print("\n===== ADD NEW TRIP =====")

    trip_name = input("Enter Trip Name: ")
    destination = input("Enter Destination: ")
    start_date = input("Enter Start Date (YYYY-MM-DD): ")
    end_date = input("Enter End Date (YYYY-MM-DD): ")
    budget = float(input("Enter Trip Budget: "))

    conn = get_connection()

    if conn is None:
        print("Database connection failed!")
        return

    cursor = conn.cursor()

    query = """
        INSERT INTO trips
        (trip_name, destination, start_date, end_date, budget)
        VALUES (%s, %s, %s, %s, %s)
    """

    values = (
        trip_name,
        destination,
        start_date,
        end_date,
        budget
    )

    try:
        cursor.execute(query, values)
        conn.commit()

        print("\nTrip Added Successfully!")

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        conn.close()


# View All Trips
def view_trips():

    conn = get_connection()

    if conn is None:
        return

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM trips")

    records = cursor.fetchall()

    print("\n===== ALL TRIPS =====")

    for trip in records:
        print(trip)

    cursor.close()
    conn.close()


if __name__ == "__main__":

    add_trip()

    view_trips()
