# app/routes.py

from flask import Blueprint, jsonify , session,render_template , redirect , url_for , request , flash
from flask_login import login_user, logout_user
from flask_login import login_required , current_user

from app.utils import fetch_currencies
from .models import Account, Category, Setting, db, User
from app import bcrypt

bp = Blueprint('auth' , __name__, url_prefix='/auth')
main = Blueprint('main', __name__)

@main.route('/')
def index():
     return render_template('index.html')


@bp.route('/register', methods=['GET', 'POST'])# those methods are built-in http request methods that are part of the http protocol

#GET -> used to request data from the server
# POST -> used to submit data to the server 
def register():
    if request.method == 'POST':
        # request is a global object in Flask that holds the data of the current request.
        #The request object in Flask provides access to all parts of the incoming HTTP request
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        currency = request.form['currency']
        # The request object in Flask provides access to all parts of the incoming HTTP request

        if User.query.filter_by(username=username).first():
            flash('Username already taken', 'danger')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('auth.register'))

        # Create a new user and set the password hash
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        # Create default accounts for the user
        Account.create_default_accounts(user.id)

        # Create default categories for the user
        Category.create_default_categories(user.id)

        # Create default settings for the user
        default_setting = Setting(user_id=user.id, currency=currency)
        db.session.add(default_setting)
        db.session.commit()

        redirect(url_for('auth.login'))

    currencies = fetch_currencies()  # Replace with a list if `fetch_currencies()` is not implemented
    return render_template('register.html', currencies=currencies)


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard_routes.dashboard'))  
        else:
            return redirect(url_for('auth.login'))

    return render_template('login.html')

@bp.route('/logout') 
def logout():
    logout_user()
    session.clear
    return render_template('index.html')

@login_required
@bp.route('/profile', methods=['GET', 'POST'])
def profile():
   
    return render_template('profile.html' , user= current_user)

@bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    user_setting = Setting.query.filter_by(user_id=current_user.id).first()

    if request.method == 'POST':
        new_currency = request.form['currency']
        user_setting.currency = new_currency
        db.session.commit()
        return redirect(url_for('auth.settings'))

    # Fetch currencies dynamically
    currency_list = fetch_currencies()
    return render_template('settings.html', currency_list=currency_list, current_currency=user_setting.currency)
