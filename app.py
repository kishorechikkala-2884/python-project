import os
from datetime import date

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from config.settings import MOVIES, SHOW_TIMES
from src.database import init_db
from src.booking import (
    create_booking,
    get_all_bookings,
    get_booking
)


def create_app(test_config=None):

    app = Flask(__name__)

    app.config.from_mapping(
        SECRET_KEY=os.environ.get(
            "SECRET_KEY",
            "development-only-change-this"
        ),
        DATABASE=os.path.join(
            app.instance_path,
            "bookings.db"
        )
    )

    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    init_db(app.config["DATABASE"])

    @app.route("/")
    def index():
        return render_template(
            "index.html",
            movies=MOVIES
        )

    @app.route("/book/<int:movie_id>", methods=["GET", "POST"])
    def book(movie_id):

        movie = next(
            (m for m in MOVIES if m["id"] == movie_id),
            None
        )

        if movie is None:
            return "Movie not found", 404

        if request.method == "POST":

            customer_name = request.form.get(
                "customer_name", ""
            ).strip()

            show_date = request.form.get("show_date", "")
            show_time = request.form.get("show_time", "")

            try:
                tickets = int(request.form.get("tickets", "0"))
            except ValueError:
                tickets = 0

            try:
                selected_date = date.fromisoformat(show_date)
            except ValueError:
                selected_date = None

            if not customer_name or len(customer_name) > 100:
                flash("Enter a valid customer name.")
                return redirect(url_for("book", movie_id=movie_id))

            if selected_date is None or selected_date < date.today():
                flash("Select a valid current or future date.")
                return redirect(url_for("book", movie_id=movie_id))

            if show_time not in SHOW_TIMES:
                flash("Select a valid show time.")
                return redirect(url_for("book", movie_id=movie_id))

            if tickets < 1 or tickets > 10:
                flash("You can book between 1 and 10 tickets.")
                return redirect(url_for("book", movie_id=movie_id))

            booking_id = create_booking(
                app.config["DATABASE"],
                customer_name,
                movie["name"],
                show_date,
                show_time,
                tickets,
                movie["price"]
            )

            return redirect(
                url_for(
                    "confirmation",
                    booking_id=booking_id
                )
            )

       return render_template(
    "booking.html",
    movie=movie,
    show_times=SHOW_TIMES,
    today=date.today().isoformat()
)

    @app.route("/confirmation/<int:booking_id>")
    def confirmation(booking_id):

        booking = get_booking(
            app.config["DATABASE"],
            booking_id
        )

        if booking is None:
            return "Booking not found", 404

        return render_template(
            "confirmation.html",
            booking=booking
        )

    @app.route("/bookings")
    def bookings():

        all_bookings = get_all_bookings(
            app.config["DATABASE"]
        )

        return render_template(
            "bookings.html",
            bookings=all_bookings
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
