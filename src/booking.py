from src.database import get_connection


def create_booking(
    db_path,
    customer_name,
    movie_name,
    show_date,
    show_time,
    tickets,
    price
):
    total_price = tickets * price

    connection = get_connection(db_path)

    cursor = connection.execute("""
        INSERT INTO bookings (
            customer_name,
            movie_name,
            show_date,
            show_time,
            tickets,
            total_price
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        customer_name,
        movie_name,
        show_date,
        show_time,
        tickets,
        total_price
    ))

    booking_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return booking_id


def get_all_bookings(db_path):
    connection = get_connection(db_path)

    bookings = connection.execute(
        "SELECT * FROM bookings ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return bookings


def get_booking(db_path, booking_id):
    connection = get_connection(db_path)

    booking = connection.execute(
        "SELECT * FROM bookings WHERE id = ?",
        (booking_id,)
    ).fetchone()

    connection.close()

    return booking
