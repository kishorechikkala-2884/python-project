from datetime import date

from app import create_app


def test_home_page(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db")
    })

    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"Available Movies" in response.data


def test_movie_booking(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db")
    })

    client = app.test_client()

    response = client.post(
        "/book/1",
        data={
            "customer_name": "Kishore",
            "show_date": date.today().isoformat(),
            "show_time": "07:00 PM",
            "tickets": "2"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Booking Successful" in response.data
    assert b"400" in response.data


def test_invalid_movie(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db")
    })

    client = app.test_client()

    response = client.get("/book/999")

    assert response.status_code == 404


def test_invalid_ticket_count(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db")
    })

    client = app.test_client()

    response = client.post(
        "/book/1",
        data={
            "customer_name": "Kishore",
            "show_date": date.today().isoformat(),
            "show_time": "07:00 PM",
            "tickets": "20"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"between 1 and 10" in response.data
