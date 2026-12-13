
import sqlite3
from pathlib import Path
from datetime import datetime

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, abort, render_template_string
)

MOVIES = [
    {
        "id": 1,
        "title": "Avengers Endgame",
        "name": "Avengers Endgame",
        "genre": "Action",
        "duration": "3 hours 1 minute",
        "price": 200
    },
    {
        "id": 2,
        "title": "Interstellar",
        "name": "Interstellar",
        "genre": "Sci-Fi",
        "duration": "2 hours 49 minutes",
        "price": 180
    },
    {
        "id": 3,
        "title": "Inception",
        "name": "Inception",
        "genre": "Thriller",
        "duration": "2 hours 28 minutes",
        "price": 150
    },
    {
        "id": 4,
        "title": "Jawan",
        "name": "Jawan",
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
                    email TEXT NOT NULL,
                    movie TEXT NOT NULL,
                    seats INTEGER NOT NULL,
                    total_amount INTEGER NOT NULL,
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

    @app.route("/book", defaults={"movie_id": None}, methods=["GET", "POST"])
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

        name = (
            request.form.get("customer_name")
            or request.form.get("name")
            or ""
        ).strip()

        email = request.form.get("email", "").strip()

        try:
            selected_id = int(
                request.form.get("movie_id")
                or (movie_id if movie_id is not None else 0)
            )
            seats = int(
                request.form.get("seats")
                or request.form.get("tickets")
                or request.form.get("quantity")
                or 0
            )
        except ValueError:
            return "Invalid booking details", 400

        selected_movie = get_movie(selected_id)

        if selected_movie is None:
            abort(404)

        if not name or not email:
            return "Name and email are required", 400

        if not 1 <= seats <= 10:
            return "Please select between 1 and 10 seats", 400

        total = selected_movie["price"] * seats

        with sqlite3.connect(app.config["DATABASE"]) as conn:
            cursor = conn.execute("""
                INSERT INTO bookings
                (customer_name, email, movie, seats,
                 total_amount, booking_date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                name,
                email,
                selected_movie["title"],
                seats,
                total,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))
            booking_id = cursor.lastrowid
            conn.commit()

        booking_details = {
            "id": booking_id,
            "customer_name": name,
            "email": email,
            "movie": selected_movie["title"],
            "seats": seats,
            "total_amount": total
        }

        return render_template_string("""
            <!DOCTYPE html>
            <html>
            <head><title>Booking Successful</title></head>
            <body>
                <h1>Booking Successful</h1>
                <p>Booking ID: {{ booking.id }}</p>
                <p>Customer: {{ booking.customer_name }}</p>
                <p>Movie: {{ booking.movie }}</p>
                <p>Seats: {{ booking.seats }}</p>
                <p>Total: Rs. {{ booking.total_amount }}</p>
                <a href="/">Home</a>
            </body>
            </html>
        """, booking=booking_details)

    @app.route("/bookings")
    def bookings():
        with sqlite3.connect(app.config["DATABASE"]) as conn:
            conn.row_factory = sqlite3.Row
            records = conn.execute(
                "SELECT * FROM bookings ORDER BY id DESC"
            ).fetchall()

        return render_template("bookings.html", bookings=records)

    with app.app_context():
        init_db()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)



