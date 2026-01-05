import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import Category, User

def seed_default_categories():
    users = User.query.all()
    income_categories = ['Awards', 'Coupons', 'Grants', 'Lottery', 'Refunds', 'Rental', 'Salary', 'Sale']
    expense_categories = ['Beauty', 'Baby', 'Car Bills', 'Clothing', 'Education', 'Electronics',
                          'Health', 'Food', 'Entertainment', 'Home', 'Shopping', 'Social',
                          'Sport', 'Tax', 'Telephone', 'Transportation']

    for user in users:
        for name in income_categories:
            # Only add if not already exists
            if not Category.query.filter_by(user_id=user.id, name=name, type='income').first():
                category = Category(user_id=user.id, name=name, type='income')
                db.session.add(category)

        for name in expense_categories:
            if not Category.query.filter_by(user_id=user.id, name=name, type='expense').first():
                category = Category(user_id=user.id, name=name, type='expense')
                db.session.add(category)

    db.session.commit()
    print("Default categories seeded for all users.")

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        seed_default_categories()
