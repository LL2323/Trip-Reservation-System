from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///reservations.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


@app.route("/")
def home():
    return """
    <h1>Trip Reservation System</h1>
    <p><a href="/reserve">Reserve a seat</a></p>
    <p><a href="/admin">Administrator login</a></p>
    """


@app.route("/reserve", methods=["GET", "POST"])
def reserve():
    message = ""

    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()

        try:
            row = int(request.form.get("row", ""))
            column = int(request.form.get("column", ""))
        except ValueError:
            message = "Enter a valid row and seat number"
        else:
            if not first_name or not last_name:
                message = "Enter your first and last name"
            elif row < 1 or row > 12 or column < 1 or column > 4:
                message = "Choose a row from 1 to 12 and a seat from 1 to 4"
            else:
                message = "The seat details are correct"

    return f"""
    <h1>Reserve a Seat</h1>
    <p>{message}</p>
    <form method="post">
        <label>First name: <input name="first_name" required></label><br>
        <label>Last name: <input name="last_name" required></label><br>
        <label>Row (1-12): <input name="row" type="number" min="1" max="12" required></label><br>
        <label>Seat (1-4): <input name="column" type="number" min="1" max="4" required></label><br>
        <button type="submit">Check seat details</button>
    </form>
    <a href="/">Main menu</a>
    """


@app.route("/admin")
def admin():
    return '<h1>Administrator Login</h1><a href="/">Main menu</a>'


app.run(debug=True)
