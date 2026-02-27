import os
import random
import json
import re
from datetime import datetime, timedelta
from flask import Flask, render_template, redirect, url_for, request, flash, session, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Destination, PackageBooking, FlightBooking, TrainBooking, BusBooking, HotelBooking
from werkzeug.security import generate_password_hash, check_password_hash

# Initialize app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey_for_travel_app_india'
basedir = os.path.abspath(os.path.dirname(__file__))
# Configure SQLite DB
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'travel.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)

from models import login_manager
login_manager.init_app(app)
login_manager.login_view = 'login'

@app.before_request
def create_tables():
    app.before_request_funcs[None].remove(create_tables)
    db.create_all()
    seed_data()

def seed_data():
    if not Destination.query.first():
        d1 = Destination(
            name="Kerala Backwaters",
            description="Cruise through the serene, palm-fringed backwaters of Kerala on a traditional houseboat.",
            image_url="https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=800&q=80",
            price=450.00
        )
        d2 = Destination(
            name="Jaipur, Rajasthan",
            description="Explore the majestic forts, palaces, and vibrant culture of the Pink City.",
            image_url="https://images.unsplash.com/photo-1477587458883-47145ed94245?auto=format&fit=crop&w=800&q=80",
            price=300.00
        )
        d3 = Destination(
            name="Ladakh, Himalayas",
            description="Discover breathtaking landscapes, crystal clear lakes, and ancient monasteries in the land of high passes.",
            image_url="https://images.unsplash.com/photo-1549721063-2fdb36125039?auto=format&fit=crop&w=800&q=80",
            price=600.00
        )
        d4 = Destination(
            name="Goa Beaches",
            description="Relax on pristine beaches, enjoy vibrant nightlife, and experience Portuguese-infused culture.",
            image_url="https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=800&q=80",
            price=350.00
        )
        db.session.add_all([d1, d2, d3, d4])
        db.session.commit()

# --- Core Routes ---

@app.route('/')
def index():
    destinations = Destination.query.all()
    return render_template('index.html', destinations=destinations)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('auth.html', is_login=True)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))
            
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password_hash=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! You can now log in.', 'success')
        return redirect(url_for('login'))
    return render_template('auth.html', is_login=False)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/bookings')
@login_required
def bookings():
    packages = PackageBooking.query.filter_by(user_id=current_user.id).all()
    flights = FlightBooking.query.filter_by(user_id=current_user.id).all()
    trains = TrainBooking.query.filter_by(user_id=current_user.id).all()
    buses = BusBooking.query.filter_by(user_id=current_user.id).all()
    hotels = HotelBooking.query.filter_by(user_id=current_user.id).all()
    
    return render_template('bookings.html', 
                           packages=packages, 
                           flights=flights, 
                           trains=trains, 
                           buses=buses, 
                           hotels=hotels)

# --- Direct Bookings ---

@app.route('/book/package/<int:destination_id>', methods=['POST'])
@login_required
def book_package(destination_id):
    destination = Destination.query.get_or_404(destination_id)
    booking = PackageBooking(user_id=current_user.id, destination_id=destination.id)
    db.session.add(booking)
    db.session.commit()
    flash(f'Successfully booked package to {destination.name}!', 'success')
    return redirect(url_for('bookings'))

# --- Search & Checkout Flow ---

def generate_dummy_options(booking_type, details):
    options = []
    if booking_type == 'flight':
        airlines = ['IndiGo', 'Air India', 'Vistara', 'SpiceJet', 'Akasa Air']
        base_price = random.randint(3000, 8000)
        num_options = random.randint(8, 10)
        for i in range(num_options):
            options.append({
                'id': i,
                'provider': random.choice(airlines),
                'price': base_price + random.randint(-1000, 2000),
                'time': f"{random.randint(6, 20):02d}:00 - {random.randint(8, 23):02d}:30"
            })
    elif booking_type == 'train':
        trains = ['Rajdhani Express', 'Shatabdi Express', 'Vande Bharat', 'Duronto Express']
        base_price = random.randint(800, 3000)
        num_options = random.randint(8, 10)
        for i in range(num_options):
            options.append({
                'id': i,
                'provider': random.choice(trains),
                'price': base_price + random.randint(-300, 500),
                'time': f"{random.randint(5, 22):02d}:15"
            })
    elif booking_type == 'bus':
        buses = ['Zingbus', 'IntrCity SmartBus', 'VRL Travels', 'Orange Tours']
        base_price = random.randint(500, 1500)
        num_options = random.randint(8, 10)
        for i in range(num_options):
            options.append({
                'id': i,
                'provider': random.choice(buses),
                'price': base_price + random.randint(-200, 300),
                'time': f"{random.randint(18, 23):02d}:00 (Overnight)"
            })
    elif booking_type == 'hotel':
        hotels = ['Taj Palace', 'ITC Rajputana', 'Oberoi Amarvilas', 'Lemon Tree Premier', 'Radisson Blu']
        base_price = random.randint(2000, 15000)
        num_options = random.randint(8, 10)
        for i in range(num_options):
            options.append({
                'id': i,
                'provider': f"{random.choice(hotels)} - {details.get('city', 'City')}",
                'price': base_price + random.randint(-500, 5000),
                'rating': round(random.uniform(3.5, 5.0), 1)
            })
    
    # Sort by price
    return sorted(options, key=lambda x: x['price'])

@app.route('/search/<type>', methods=['POST'])
@login_required
def search(type):
    # Retrieve form data based on type
    details = request.form.to_dict()
    details['type'] = type
    
    # Determine the search keyword for the background image
    bg_keyword = "India"
    if type in ['flight', 'train', 'bus']:
        bg_keyword = details.get('destination', 'India')
    elif type == 'hotel':
        bg_keyword = details.get('city', 'India')
        
    details['bg_keyword'] = bg_keyword

    # Generate dummy options
    options = generate_dummy_options(type, details)
    
    # Store search details in session to use during checkout
    session['search_details'] = details
    session['search_options'] = options
    
    return render_template('search_results.html', type=type, details=details, options=options, bg_keyword=bg_keyword)

@app.route('/checkout/<int:option_id>')
@login_required
def checkout(option_id):
    details = session.get('search_details')
    options = session.get('search_options')
    
    if not details or not options:
        flash('Session expired. Please search again.', 'danger')
        return redirect(url_for('index'))
        
    selected_option = next((opt for opt in options if opt['id'] == option_id), None)
    if not selected_option:
        flash('Invalid option selected.', 'danger')
        return redirect(url_for('index'))
        
    session['selected_option'] = selected_option
    return render_template('checkout.html', details=details, option=selected_option)

@app.route('/process_payment', methods=['POST'])
@login_required
def process_payment():
    details = session.get('search_details')
    option = session.get('selected_option')
    
    if not details or not option:
        flash('Payment failed due to session timeout. Please try again.', 'danger')
        return redirect(url_for('index'))
        
    b_type = details['type']
    
    # Extract passenger details
    count = int(details.get('passengers', details.get('guests', 1)))
    passengers_list = []
    for i in range(1, count + 1):
        p_name = request.form.get(f'passenger_{i}_name', '')
        p_age = request.form.get(f'passenger_{i}_age', '')
        if p_name:
            passengers_list.append({'name': p_name, 'age': p_age})
    passenger_details_json = json.dumps(passengers_list) if passengers_list else None
    
    try:
        if b_type == 'flight':
            date_obj = datetime.strptime(details['date'], '%Y-%m-%d').date()
            booking = FlightBooking(user_id=current_user.id, origin=details['origin'], destination=details['destination'], 
                                   date=date_obj, passengers=details.get('passengers', 1), provider=option['provider'], price=option['price'], passenger_details=passenger_details_json)
        elif b_type == 'train':
            date_obj = datetime.strptime(details['date'], '%Y-%m-%d').date()
            booking = TrainBooking(user_id=current_user.id, origin=details['origin'], destination=details['destination'], 
                                  date=date_obj, train_class=details['class'], passengers=details.get('passengers', 1), provider=option['provider'], price=option['price'], passenger_details=passenger_details_json)
        elif b_type == 'bus':
            date_obj = datetime.strptime(details['date'], '%Y-%m-%d').date()
            booking = BusBooking(user_id=current_user.id, origin=details['origin'], destination=details['destination'], 
                                date=date_obj, passengers=details.get('passengers', 1), provider=option['provider'], price=option['price'], passenger_details=passenger_details_json)
        elif b_type == 'hotel':
            check_in_obj = datetime.strptime(details['check_in'], '%Y-%m-%d').date()
            check_out_obj = datetime.strptime(details['check_out'], '%Y-%m-%d').date()
            booking = HotelBooking(user_id=current_user.id, city=details['city'], check_in=check_in_obj, 
                                  check_out=check_out_obj, guests=details.get('guests', 1), provider=option['provider'], price=option['price'], passenger_details=passenger_details_json)
                                  
        db.session.add(booking)
        db.session.commit()
        
        # Clear session
        session.pop('search_details', None)
        session.pop('search_options', None)
        session.pop('selected_option', None)
        
        flash('Payment Successful! Your booking is confirmed.', 'success')
        return redirect(url_for('bookings'))
        
    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        flash(f'An error occurred while processing your booking: {str(e)}', 'danger')
        return redirect(url_for('index'))

# --- Voice Interaction API ---

def parse_voice_query(query):
    query = query.lower()
    details = {}
    
    # Identify type
    if 'flight' in query or 'fly' in query:
        details['type'] = 'flight'
    elif 'train' in query:
        details['type'] = 'train'
        details['class'] = 'SL' # Default
    elif 'bus' in query:
        details['type'] = 'bus'
    elif 'hotel' in query or 'room' in query or 'stay' in query:
        details['type'] = 'hotel'
        
    if not details.get('type'):
        return {'status': 'error', 'message': "Please specify if you want to book a flight, train, bus, or hotel."}
        
    # Extract locations (Very basic regex for illustrative purposes)
    if details['type'] in ['flight', 'train', 'bus']:
        # e.g., "from Delhi to Mumbai"
        from_match = re.search(r'from\s+([a-zA-Z]+)', query)
        to_match = re.search(r'to\s+([a-zA-Z]+)', query)
        if from_match:
            details['origin'] = from_match.group(1).capitalize()
        if to_match:
            details['destination'] = to_match.group(1).capitalize()
            
        if not details.get('origin') or not details.get('destination'):
            return {'status': 'incomplete', 'message': f"I understood you want a {details['type']}, but I need to know your origin and destination. For example, say 'book a {details['type']} from Delhi to Mumbai'."}
            
    elif details['type'] == 'hotel':
        in_match = re.search(r'in\s+([a-zA-Z]+)', query)
        at_match = re.search(r'at\s+([a-zA-Z]+)', query)
        city_match = in_match or at_match
        if city_match:
            details['city'] = city_match.group(1).capitalize()
        else:
            return {'status': 'incomplete', 'message': "For a hotel booking, please specify the city. For example, say 'book a hotel in Jaipur'."}

    # Extract Dates
    today = datetime.now()
    if 'tomorrow' in query:
        date_obj = today + timedelta(days=1)
        details['date'] = date_obj.strftime('%Y-%m-%d')
        details['check_in'] = details['date']
        details['check_out'] = (date_obj + timedelta(days=1)).strftime('%Y-%m-%d')
    elif 'today' in query:
        details['date'] = today.strftime('%Y-%m-%d')
        details['check_in'] = details['date']
        details['check_out'] = (today + timedelta(days=1)).strftime('%Y-%m-%d')
    else:
        # Fallback to tomorrow if no date specified for demo purposes
        date_obj = today + timedelta(days=1)
        details['date'] = date_obj.strftime('%Y-%m-%d')
        details['check_in'] = details['date']
        details['check_out'] = (date_obj + timedelta(days=1)).strftime('%Y-%m-%d')

    # Passengers / Guests
    passenger_match = re.search(r'(\d+)\s+(passenger|people|person|guest)', query)
    num_people = int(passenger_match.group(1)) if passenger_match else 1
    
    if details['type'] == 'hotel':
        details['guests'] = get_num_people(query, 2) # default 2 for hotels
    else:
        details['passengers'] = get_num_people(query, 1)

    return {'status': 'success', 'details': details}
    
def get_num_people(query, default):
    # Map text numbers to ints
    num_map = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}
    for word, num in num_map.items():
        if word in query: return num
    match = re.search(r'(\d+)\s+(passenger|people|person|guest)', query)
    return int(match.group(1)) if match else default

@app.route('/api/voice_parse', methods=['POST'])
@login_required
def voice_parse():
    data = request.get_json()
    query = data.get('query', '')
    
    if not query:
        return jsonify({'status': 'error', 'message': "No voice query received."})
        
    parse_result = parse_voice_query(query)
    
    if parse_result['status'] != 'success':
        return jsonify(parse_result)
        
    details = parse_result['details']
    type = details['type']
    
    # Determine the search keyword for the background image
    bg_keyword = "India"
    if type in ['flight', 'train', 'bus']:
        bg_keyword = details.get('destination', 'India')
    elif type == 'hotel':
        bg_keyword = details.get('city', 'India')
        
    details['bg_keyword'] = bg_keyword
    
    # Generate dummy options
    options = generate_dummy_options(type, details)
    
    # Store search details in session to use during checkout
    session['search_details'] = details
    session['search_options'] = options
    
    if options:
        cheapest = options[0]
        msg = f"I found {len(options)} options for your {type}. The cheapest is {cheapest['provider']} at {cheapest['price']} rupees. Redirecting you to the search results now."
        return jsonify({
            'status': 'success', 
            'message': msg,
            'redirect_url': url_for('search_results_get', type=type)
        })
    else:
        return jsonify({'status': 'error', 'message': "I'm sorry, no options were found for that request."})

@app.route('/search_results/<type>', methods=['GET'])
@login_required
def search_results_get(type):
    details = session.get('search_details')
    options = session.get('search_options')
    
    if not details or not options:
        flash('Session expired or no search performed. Please search again.', 'danger')
        return redirect(url_for('index'))
        
    bg_keyword = details.get('bg_keyword', 'India')
    return render_template('search_results.html', type=type, details=details, options=options, bg_keyword=bg_keyword)

@app.route('/download_ticket/<b_type>/<int:booking_id>')
@login_required
def download_ticket(b_type, booking_id):
    booking = None
    if b_type == 'package':
        booking = PackageBooking.query.get_or_404(booking_id)
    elif b_type == 'flight':
        booking = FlightBooking.query.get_or_404(booking_id)
    elif b_type == 'train':
        booking = TrainBooking.query.get_or_404(booking_id)
    elif b_type == 'bus':
        booking = BusBooking.query.get_or_404(booking_id)
    elif b_type == 'hotel':
        booking = HotelBooking.query.get_or_404(booking_id)
        
    if booking.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('bookings'))
        
    p_details = []
    if hasattr(booking, 'passenger_details') and booking.passenger_details:
        try:
            p_details = json.loads(booking.passenger_details)
        except:
            p_details = [{'name': booking.passenger_details, 'age': ''}]
            
    return render_template('ticket.html', booking=booking, b_type=b_type, p_details=p_details)

if __name__ == '__main__':
    app.run(debug=True)
