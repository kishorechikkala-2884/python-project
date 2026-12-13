
import sqlite3
from pathlib import Path
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash

MOVIES = [
    {"id": 1, "title": "Avengers Endgame", "price": 200},
    {"id": 2, "title": "Interstellar", "price": 180},
    {"id": 3, "title": "Inception", "price": 150},
    {"id": 4, "title": "Jawan", "price": 180},
]


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "movie-booking-secret-key"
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
            (m for m in MOVIES if m["id"] == movie_id),
            None
        )

    @app.route("/")
    def home():
        return render_template("index.html", movies=MOVIES)

    @app.route("/book", methods=["GET", "POST"])
    @app.route("/book/<int:movie_id>", methods=["GET", "POST"])
    def book(movie_id=None):
        movie = get_movie(movie_id) if movie_id else None

        if request.method == "POST":
            name = request.form.get("customer_name", "").strip()
            email = request.form.get("email", "").strip()

            try:
                selected_id = int(request.form.get("movie_id", "0"))
                seats = int(request.form.get("seats", "0"))
            except ValueError:
                flash("Invalid booking details")
                return redirect(url_for("home"))

            selected_movie = get_movie(selected_id)

            if not name or not email:
                flash("Name and email are required")
                return redirect(url_for("home"))

            if selected_movie is None:
                flash("Invalid movie selected")
                return redirect(url_for("home"))

            if not 1 <= seats <= 10:
                flash("Select between 1 and 10 seats")
                return redirect(url_for("home"))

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

                booking = {
                    "id": cursor.lastrowid,
                    "customer_name": name,
                    "email": email,
                    "movie": selected_movie["title"],
                    "seats": seats,
                    "total_amount": total
                }
                conn.commit()

            return render_template(
                "confirmation.html",
                booking=booking
            )

        return render_template(
            "booking.html",
            movies=MOVIES,
            movie=movie
        )

    @app.route("/bookings")
    def bookings():
        with sqlite3.connect(app.config["DATABASE"]) as conn:
            conn.row_factory = sqlite3.Row
            records = conn.execute(
                "SELECT * FROM bookings ORDER BY id DESC"
            ).fetchall()

        return render_template(
            "bookings.html",
            bookings=records
        )

    with app.app_context():
        init_db()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)


