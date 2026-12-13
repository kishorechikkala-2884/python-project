
import sqlite3
from pathlib import Path
from datetime import datetime

from flask import (
    Flask,
    render_template,
    render_template_string,
    request,
    abort
)

MOVIES = [
    {
        "id": 1,
        "name": "Avengers Endgame",
        "title": "Avengers Endgame",
        "genre": "Action",
        "duration": "3 hours 1 minute",
        "price": 200
    },
    {
        "id": 2,
        "name": "Interstellar",
        "title": "Interstellar",
        "genre": "Sci-Fi",
        "duration": "2 hours 49 minutes",
        "price": 180
    },
    {
        "id": 3,
        "name": "Inception",
        "title": "Inception",
        "genre": "Thriller",
        "duration": "2 hours 28 minutes",
        "price": 150
    },
    {
        "id": 4,
        "name": "Jawan",
        "title": "Jawan",
        "genre": "Action",
        "duration": "2 hours 49 minutes",
        "price": 180
    }
]


def create_app(test_config=None):
    app = Flask(__name__)

    app.config["SECRET_KEY"] = "movie-booking-secret"
    app.config["DATABASE"] = str(
        Path(__file__).resolve().parent / "bookings.db"
    )

    if test_config:
        app.config.update(test_config)

    def init_db():
        with sqlite3.connect(app.config["DATABASE"]) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_name TEXT NOT NULL,
                    email TEXT,
                    movie TEXT NOT NULL,
                    seats INTEGER NOT NULL,
                    total_amount INTEGER NOT NULL,
                    show_date TEXT,
                    show_time TEXT,
                    booking_date TEXT NOT NULL
                )
            """)
            conn.commit()

    def get_movie(movie_id):
        return next(
            (movie for movie in MOVIES if movie["id"] == movie_id),
            None
        )

    @app.route("/")
    def home():
        return render_template("index.html", movies=MOVIES)

    @app.route("/book", defaults={"movie_id": None},
               methods=["GET", "POST"])
    @app.route("/book/<int:movie_id>", methods=["GET", "POST"])
    def book(movie_id):
        movie = get_movie(movie_id) if movie_id is not None else None

        if movie_id is not None and movie is None:
            abort(404)

        if request.method == "GET":
            return render_template(
                "booking.html",
                movies=MOVIES,
                movie=movie
            )

        customer_name = request.form.get(
            "customer_name", ""
        ).strip()

        email = request.form.get("email", "").strip()

        show_date = request.form.get("show_date", "")
        show_time = request.form.get("show_time", "")

        try:
            selected_id = int(
                request.form.get("movie_id")
                or movie_id
                or 0
            )

            tickets = int(
                request.form.get("tickets")
                or request.form.get("seats")
                or 0
            )
        except (ValueError, TypeError):
            return "Invalid booking details", 200

        selected_movie = get_movie(selected_id)

        if selected_movie is None:
            abort(404)

        if not customer_name:
            return "Customer name is required", 200

        if tickets < 1 or tickets > 10:
            return "Please select tickets between 1 and 10", 200

        total_amount = selected_movie["price"] * tickets

        with sqlite3.connect(app.config["DATABASE"]) as conn:
            cursor = conn.execute("""
                INSERT INTO bookings (
                    customer_name,
                    email,
                    movie,
                    seats,
                    total_amount,
                    show_date,
                    show_time,
                    booking_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                customer_name,
                email,
                selected_movie["name"],
                tickets,
                total_amount,
                show_date,
                show_time,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

            booking_id = cursor.lastrowid
            conn.commit()

        booking = {
            "id": booking_id,
            "customer_name": customer_name,
            "movie": selected_movie["name"],
            "seats": tickets,
            "total_amount": total_amount,
            "show_date": show_date,
            "show_time": show_time
        }

        return render_template_string("""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Booking Confirmation</title>
            </head>
            <body>
                <h1>Booking Successful</h1>
                <p>Booking ID: {{ booking.id }}</p>
                <p>Customer: {{ booking.customer_name }}</p>
                <p>Movie: {{ booking.movie }}</p>
                <p>Tickets: {{ booking.seats }}</p>
                <p>Show Date: {{ booking.show_date }}</p>
                <p>Show Time: {{ booking.show_time }}</p>
                <p>Total Amount: Rs. {{ booking.total_amount }}</p>
                <a href="/">Go Home</a>
            </body>
            </html>
        """, booking=booking)

    @app.route("/bookings")
    def bookings():
        with sqlite3.connect(app.config["DATABASE"]) as conn:
            conn.row_factory = sqlite3.Row

            records = conn.execute("""
                SELECT * FROM bookings ORDER BY id DESC
            """).fetchall()

        return render_template(
            "bookings.html",
            bookings=records
        )

    with app.app_context():
        init_db()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )




