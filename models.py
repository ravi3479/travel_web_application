from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, LoginManager
from datetime import datetime

db = SQLAlchemy()
login_manager = LoginManager()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    
    # Relationships
    package_bookings = db.relationship('PackageBooking', backref='user', lazy=True)
    flight_bookings = db.relationship('FlightBooking', backref='user', lazy=True)
    train_bookings = db.relationship('TrainBooking', backref='user', lazy=True)
    bus_bookings = db.relationship('BusBooking', backref='user', lazy=True)
    hotel_bookings = db.relationship('HotelBooking', backref='user', lazy=True)

class Destination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(500), nullable=False)
    price = db.Column(db.Float, nullable=False)
    bookings = db.relationship('PackageBooking', backref='destination', lazy=True)

class PackageBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey('destination.id'), nullable=False)
    passenger_details = db.Column(db.Text, nullable=True)
    booking_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

class FlightBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    origin = db.Column(db.String(100), nullable=False)
    destination = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)
    passengers = db.Column(db.Integer, nullable=False)
    provider = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    passenger_details = db.Column(db.Text, nullable=True)
    booking_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

class TrainBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    origin = db.Column(db.String(100), nullable=False)
    destination = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)
    train_class = db.Column(db.String(50), nullable=False)
    passengers = db.Column(db.Integer, nullable=False, default=1)
    provider = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    passenger_details = db.Column(db.Text, nullable=True)
    booking_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

class BusBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    origin = db.Column(db.String(100), nullable=False)
    destination = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)
    passengers = db.Column(db.Integer, nullable=False, default=1)
    provider = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    passenger_details = db.Column(db.Text, nullable=True)
    booking_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

class HotelBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    guests = db.Column(db.Integer, nullable=False)
    provider = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    passenger_details = db.Column(db.Text, nullable=True)
    booking_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
