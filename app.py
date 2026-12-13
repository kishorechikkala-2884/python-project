
import os
import sqlite3
from pathlib import Path
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "movie-booking-secret-key"

# Database location
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "bookings.db"

# Available movies
MOVIES = [
    {"id": 1, "title": "Avengers Endgame", "price": 200},
    {"id": 2, "title": "Interstellar", "price": 180},
    {"id": 3, "title": "Inception", "price": 150},
    {"id": 4, "title": "Jawan", "price": 180},
]


# Create database and table
def init_db():
    with sqlite3.connect(DATABASE) as conn:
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


# Find movie by ID
def get_movie(movie_id):
    for movie in MOVIES:
        if movie["id"] == movie_id:
            return movie
    return None


# Home page
@app.route("/")
def home():
    return render_template("index.html", movies=MOVIES)


# Booking page
@app.route("/book", defaults={"movie_id": None}, methods=["GET", "POST"])
@app.route("/book/<int:movie_id>", methods=["GET", "POST"])
def book(movie_id):
    movie = get_movie(movie_id) if movie_id else None

    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        email = request.form.get("email", "").strip()

        selected_movie_id = request.form.get("movie_id", "")
        try:
            selected_movie_id = int(selected_movie_id)
            seats = int(request.form.get("seats", "0"))
        except ValueError:
            flash("Please enter valid booking details.")
            return redirect(url_for("home"))

        selected_movie = get_movie(selected_movie_id)

        if not customer_name or not email:
            flash("Please enter your name and email.")
            return redirect(url_for("book", movie_id=selected_movie_id))

        if not selected_movie:
            flash("Please select a valid movie.")
            return redirect(url_for("home"))

        if seats < 1 or seats > 10:
            flash("Please select between 1 and 10 seats.")
            return redirect(url_for("book", movie_id=selected_movie_id))

        total_amount = selected_movie["price"] * seats

        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.execute("""
                INSERT INTO bookings
                (customer_name, email, movie, seats,
                 total_amount, booking_date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                customer_name,
                email,
                selected_movie["title"],
                seats,
                total_amount,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

            booking_id = cursor.lastrowid
            conn.commit()

        booking_details = {
            "id": booking_id,
            "customer_name": customer_name,
            "email": email,
            "movie": selected_movie["title"],
            "seats": seats,
            "total_amount": total_amount
        }

        return render_template(
            "confirmation.html",
            booking=booking_details
        )

    return render_template(
        "booking.html",
        movies=MOVIES,
        movie=movie
    )


# Display all bookings
@app.route("/bookings")
def bookings():
    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM bookings ORDER BY id DESC"
        ).fetchall()

    return render_template("bookings.html", bookings=rows)


# Start application
init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

