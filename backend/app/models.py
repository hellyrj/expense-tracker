from datetime import datetime, timedelta, timezone, date
from sqlalchemy import func
from flask_bcrypt import Bcrypt
from app import bcrypt  # Import the bcrypt instance from app
from app import db , login_manager
from flask_login import UserMixin

from app import bcrypt  # Keep this line - it imports the initialized bcrypt instance
class User(db.Model, UserMixin):
    __tablename__ = 'users' 
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password_hash = db.Column(db.String(128), nullable=False)
    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def get_financial_summary(self):
        """Get overall financial summary for the user"""
        total_income = db.session.query(func.sum(Record.total_income)).filter_by(username=self.username).scalar() or 0.0
        total_expense = db.session.query(func.sum(Record.total_expense)).filter_by(username=self.username).scalar() or 0.0
        total_accounts_balance = db.session.query(func.sum(Account.balance)).filter_by(user_id=self.id).scalar() or 0.0
        
        return {
            'total_income': total_income,
            'total_expense': total_expense,
            'net_worth': total_income - total_expense,
            'total_accounts_balance': total_accounts_balance,
            'active_budgets': Budget.query.filter_by(username=self.username).count()
        }

class Record(db.Model):
    __tablename__ = 'records'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=False)  # Foreign Key to Account model
    username = db.Column(db.String(80), db.ForeignKey('users.username'), nullable=False)
    total_income = db.Column(db.Float, default=0.0)
    total_expense = db.Column(db.Float, default=0.0)
    date_range = db.Column(db.String(50), nullable=False)  # e.g., '2024-01', '2024-Q1'
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))  # Foreign Key to Category model
    description = db.Column(db.String(255), nullable=True)  # Add description field

    user = db.relationship('User', backref=db.backref('records', lazy=True))
    account = db.relationship('Account', backref=db.backref('records', lazy=True))
    category = db.relationship('Category', backref=db.backref('records', lazy=True))

    @property
    def net_balance(self):
        """Calculate and return the net balance dynamically."""
        return self.total_income - self.total_expense

    def calculate_net_balance(self):
        """Recalculate and update the net balance."""
        self.net_balance = self.total_income - self.total_expense

    def add_income(self, amount):
        """Add income to the record and recalculate the net balance."""
        if amount < 0:
            raise ValueError("Income amount cannot be negative.")
        self.total_income += amount
        self.calculate_net_balance()

    def add_expense(self, amount):
        """Add an expense to the record and recalculate the net balance."""
        if amount < 0:
            raise ValueError("Expense amount cannot be negative.")
        self.total_expense += amount
        self.calculate_net_balance()

    def update_income(self, new_income):
        """Update the total income value directly and recalculate the net balance."""
        if new_income < 0:
            raise ValueError("Income amount cannot be negative.")
        self.total_income = new_income
        self.calculate_net_balance()

    def update_expense(self, new_expense):
        """Update the total expense value directly and recalculate the net balance."""
        if new_expense < 0:
            raise ValueError("Expense amount cannot be negative.")
        self.total_expense = new_expense
        self.calculate_net_balance()

    def save(self):
        """Save the record to the database."""
        try:
            db.session.add(self)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            raise e

    def to_dict(self):
        """Convert the record instance to a dictionary format."""
        return {
            'id': self.id,
            'username': self.username,
            'total_income': self.total_income,
            'total_expense': self.total_expense,
            'net_balance': self.net_balance,
            'date_range': self.date_range
        }

    @staticmethod
    def get_by_user(username):
        """Retrieve a record for a specific username and date range."""
        return Record.query.filter_by(username=username)

    @staticmethod
    def get_summary_by_user(username):
        """Generate a summary for a specific user (aggregating income and expense)."""
        result = db.session.query(
            func.sum(Record.total_income).label('total_income'),
            func.sum(Record.total_expense).label('total_expense')
        ).filter_by(username=username).first()

        total_income = result.total_income if result.total_income else 0.0
        total_expense = result.total_expense if result.total_expense else 0.0
        net_balance = total_income - total_expense  # Compute net balance dynamically

        return {
            'total_income': total_income,
            'total_expense': total_expense,
            'net_balance': net_balance,
        }

    @staticmethod
    def validate_record(record):
        """Ensure only one of income or expense has a value."""
        if record.total_income > 0 and record.total_expense > 0:
            raise ValueError("A record cannot have both income and expense values.")

  

# In models.py - Update the Analysis class
class Analysis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date_range = db.Column(db.String(50))  # e.g., 'daily', 'weekly', 'monthly', 'yearly'
    period = db.Column(db.String(50))  # e.g., '2024-01', '2024-W01', '2024-Q1', '2024'
    income_data = db.Column(db.JSON)  # Store income data for charting
    expense_data = db.Column(db.JSON)  # Store expense data for charting
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('analyses', lazy=True))
    
    @staticmethod
    def generate_analysis(user_id, period_type='monthly', start_date=None, end_date=None):
        """
        Generate analysis data for different time periods
        """
        user = User.query.get(user_id)
        if not user:
            return None

        if not start_date:
            start_date = datetime.now() - timedelta(days=365)
        if not end_date:
            end_date = datetime.now()

        # Get all user records first
        records = Record.query.filter_by(username=user.username).all()
        
        income_data = {}
        expense_data = {}
        category_data = {}  # For pie chart

        for record in records:
            try:
                # Parse the date_range string based on its format
                # Handle different possible formats in date_range
                record_date_str = record.date_range
                
                # Try different date formats
                record_date = None
                for fmt in ['%Y-%m-%d', '%Y-%m', '%Y']:
                    try:
                        record_date = datetime.strptime(record_date_str, fmt)
                        break
                    except ValueError:
                        continue
                
                if not record_date:
                    continue  # Skip if we can't parse the date
                    
                # Check if record falls within the date range
                if record_date < start_date or record_date > end_date:
                    continue

                # Determine period key
                if period_type == 'daily':
                    period_key = record_date.strftime('%Y-%m-%d')
                elif period_type == 'weekly':
                    period_key = f"{record_date.strftime('%Y-W%U')}"
                elif period_type == 'monthly':
                    period_key = record_date.strftime('%Y-%m')
                elif period_type == 'yearly':
                    period_key = record_date.strftime('%Y')
                else:
                    period_key = record_date.strftime('%Y-%m')

                # Aggregate income
                if record.total_income > 0:
                    income_data[period_key] = income_data.get(period_key, 0) + record.total_income
                
                # Aggregate expenses
                if record.total_expense > 0:
                    # For trend line
                    expense_data[period_key] = expense_data.get(period_key, 0) + record.total_expense
                    
                    # For category breakdown
                    category_name = record.category.name if record.category else 'Uncategorized'
                    category_data[category_name] = category_data.get(category_name, 0) + record.total_expense
                    
            except ValueError as e:
                print(f"Error processing record {record.id}: {e}")
                continue  # Skip records with invalid date format

        # Ensure all periods have data (fill gaps with 0)
        all_periods = sorted(set(list(income_data.keys()) + list(expense_data.keys())))
        for period in all_periods:
            income_data.setdefault(period, 0)
            expense_data.setdefault(period, 0)

        # Sort by period
        income_data = dict(sorted(income_data.items()))
        expense_data = dict(sorted(expense_data.items()))

        analysis = Analysis(
            user_id=user_id,
            date_range=period_type,
            period=f"{start_date.strftime('%Y-%m-%d')}_{end_date.strftime('%Y-%m-%d')}",
            income_data=income_data,
            expense_data={'trend': expense_data, 'categories': category_data}
        )

        db.session.add(analysis)
        db.session.commit()
        return analysis

    def get_chart_data(self):
        """Format data for all chart types"""
        income_labels = list(self.income_data.keys())
        income_values = list(self.income_data.values())
        
        expense_labels = list(self.expense_data['trend'].keys())
        expense_values = list(self.expense_data['trend'].values())
        
        category_labels = list(self.expense_data['categories'].keys())
        category_values = list(self.expense_data['categories'].values())
        
        # Net worth data (income - expenses)
        net_worth_labels = income_labels  # Use income periods as base
        net_worth_values = []
        for period in net_worth_labels:
            income = self.income_data.get(period, 0)
            expense = self.expense_data['trend'].get(period, 0)
            net_worth_values.append(income - expense)

        return {
            'income_trend': {
                'labels': income_labels,
                'data': income_values,
                'total': sum(income_values)
            },
            'expense_trend': {
                'labels': expense_labels,
                'data': expense_values,
                'total': sum(expense_values)
            },
            'category_breakdown': {
                'labels': category_labels,
                'data': category_values
            },
            'net_worth': {
                'labels': net_worth_labels,
                'data': net_worth_values
            }
        }
    @classmethod
    def get_chart_by_user(cls, user_id):
        """Retrieve all analysis records for a user"""
        return cls.query.filter_by(user_id=user_id).all()

class Budget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), db.ForeignKey('users.username'), nullable=False)
    name = db.Column(db.String(100), nullable=True)
    amount = db.Column(db.Float, nullable=False)
    spent_amount = db.Column(db.Float, default=0.0)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))

    user = db.relationship('User', backref=db.backref('budgets', lazy=True))
    category = db.relationship('Category', backref=db.backref('budgets', lazy=True))

    def update_amount(self, new_amount):
        """
        Update the allocated amount for this budget.
        """
        self.amount = new_amount
        db.session.commit()

    def get_remaining_budget(self):
        """Calculate remaining budget for this category"""
        # FIXED: Remove the broken user reference
        total_expenses = db.session.query(db.func.sum(Record.total_expense)).filter(
            Record.category_id == self.category_id,
            Record.username == self.username  # Use self.username directly
        ).scalar() 

        if total_expenses is None:
            total_expenses = 0.0
        
        return self.amount - total_expenses
    
    def get_spent_amount(self):
        """Calculate how much has been spent from this budget"""
        # FIXED: Use self.username directly instead of self.user.username
        total_expenses = db.session.query(db.func.sum(Record.total_expense)).filter(
            Record.category_id == self.category_id,
            Record.username == self.username  # CHANGED
        ).scalar()
        
        if total_expenses is None:
            total_expenses = 0.0
        
        return total_expenses
    
    def get_percentage_used(self):
        """Calculate percentage of budget used"""
        if self.amount == 0:
            return 0
        return (self.get_spent_amount() / self.amount) * 100

    def add_expense(self, amount):
        """Add an expense to the spent amount"""
        self.spent_amount += amount
        db.session.commit()

    def get_remaining_budget_simple(self):
        """Simple calculation using spent_amount field"""
        return self.amount - self.spent_amount
    
    def get_percentage_used_simple(self):
        """Simple percentage calculation using spent_amount"""
        if self.amount == 0:
            return 0
        return (self.spent_amount / self.amount) * 100

    def refund_expense(self, amount):
        """Refund an expense (subtract from spent_amount)"""
        self.spent_amount -= amount
        if self.spent_amount < 0:
            self.spent_amount = 0
        db.session.commit()

class Account(db.Model):
    __tablename__ = 'accounts'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    account_type = db.Column(db.String(100), nullable=False)  # e.g., 'Cash', 'Savings', 'Credit Card'
    balance = db.Column(db.Float, default=0.0)

    user = db.relationship('User', backref=db.backref('accounts', lazy=True))

    def update_balance(self, amount):
        """
        Update the balance of the account by adding/subtracting the given amount.
        """
        self.balance += amount
        db.session.commit()


    @staticmethod
    def create_default_accounts(user_id):
        """Create default accounts for a user."""
        default_accounts = ['Cash', 'Card (Visa)', 'Savings']
        for account_type in default_accounts:
            if not Account.query.filter_by(user_id=user_id, account_type=account_type).first():
                new_account = Account(
                    user_id=user_id,
                    account_type=account_type,
                    balance=0.0
                )
                db.session.add(new_account)
        db.session.commit()


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)  # e.g., 'Salary', 'Education'
    type = db.Column(db.String(50), nullable=False)  # e.g., 'Income', 'Expense'
    amount = db.Column(db.Numeric(10,2), nullable=False, default=0)     # The amount for each income/expense
    user = db.relationship('User', backref=db.backref('categories', lazy=True))

    @staticmethod
    def create_default_categories(user_id):
        default_income = ['Awards', 'Coupons', 'Grants', 'Lottery', 'Refunds', 'Rental', 'Salary', 'Sale']
        default_expense = ['Beauty', 'Baby', 'Car Bills', 'Clothing', 'Education', 'Electronics',
                           'Health', 'Food', 'Entertainment', 'Home', 'Shopping', 'Social', 
                           'Sport', 'Tax', 'Telephone', 'Transportation']

        categories = [
            Category(user_id=user_id, name=name, type='income') for name in default_income
        ] + [
            Category(user_id=user_id, name=name, type='expense') for name in default_expense
        ]

        db.session.bulk_save_objects(categories)
        db.session.commit()




class Setting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    currency = db.Column(db.String(3), nullable=False, default='USD')

    user = db.relationship('User', backref='user_settings' , overlaps="settings")


@login_manager.user_loader
def load_user(user_id):
   return User.query.get(int(user_id))