import secrets
from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy

# Set up the Flask app and its SQLite database
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///reservations.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Define the information saved for each reservation
class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    seat_row = db.Column(db.Integer, nullable=False)
    seat_column = db.Column(db.Integer, nullable=False)
    reservation_code = db.Column(db.String(8), unique=True, nullable=False)
    price = db.Column(db.Integer, nullable=False)


# Set the price for each seat
def get_cost_matrix():
    return [[100, 75, 50, 100] for row in range(12)]


# Show the main menu
@app.route("/")
def home():
    return """
    <h1>Trip Reservation System</h1>
    <p><a href="/reserve">Reserve a seat</a></p>
    <p><a href="/admin">Administrator login</a></p>
    """


# Check and save a seat reservation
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
            elif Reservation.query.filter_by(
                seat_row=row, seat_column=column
            ).first():
                message = "That seat is already reserved"
            else:
                code = secrets.token_hex(4).upper()
                price = get_cost_matrix()[row - 1][column - 1]
                reservation = Reservation(
                    first_name=first_name,
                    last_name=last_name,
                    seat_row=row,
                    seat_column=column,
                    reservation_code=code,
                    price=price,
                )
                db.session.add(reservation)
                db.session.commit()
                message = f"Reservation saved. Code: {code}. Price: ${price}."

    return f"""
    <h1>Reserve a Seat</h1>
    <p>{message}</p>
    <form method="post">
        <label>First name: <input name="first_name" required></label><br>
        <label>Last name: <input name="last_name" required></label><br>
        <label>Row (1-12): <input name="row" type="number" min="1" max="12" required></label><br>
        <label>Seat (1-4): <input name="column" type="number" min="1" max="4" required></label><br>
        <button type="submit">Reserve seat</button>
    </form>
    <a href="/">Main menu</a>
    """


# Show the admin page
@app.route("/admin")
def admin():
    return '<h1>Administrator Login</h1><a href="/">Main menu</a>'


# Create the database tables and start the app
with app.app_context():
    db.create_all()

app.run(debug=True)
