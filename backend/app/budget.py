from flask import Blueprint, flash, request, jsonify, render_template, redirect, url_for
from flask_login import login_required, current_user
from app import db
from .models import Budget, Category, Record
from sqlalchemy import func

# Create a blueprint for budget-related routes
budgets_bp = Blueprint('budgets', __name__)

# Route to display all budgets for the logged-in user
@budgets_bp.route('/budgets', methods=['GET'])
@login_required   
def get_budgets():
    try:
        # CHANGED: Use username instead of user_id
        budgets = Budget.query.filter_by(username=current_user.username).join(Category).all()
        
        return render_template('budgets.html', budgets=budgets)
    except Exception as e:
        flash(f"Error fetching budgets: {str(e)}", 'danger')
        return redirect(url_for('dashboard_routes.dashboard'))

@budgets_bp.route('/add', methods=['GET', 'POST'])
@login_required  
def add_budget():
    try:
        # Fetch user-specific expense categories
        expense_categories = Category.query.filter_by(
            user_id=current_user.id, 
            type='expense'
        ).all()

        # If no categories, create defaults
        if not expense_categories:
            default_categories = ['Food', 'Transportation', 'Entertainment', 'Utilities', 'Rent']
            for cat_name in default_categories:
                new_category = Category(
                    user_id=current_user.id,
                    name=cat_name,
                    type='expense'
                )
                db.session.add(new_category)
            db.session.commit()
            expense_categories = Category.query.filter_by(user_id=current_user.id, type='expense').all()

        if request.method == 'POST':
            category_id = request.form.get('category_id')
            amount_str = request.form.get('amount', '0.0')
            
            # Validate inputs
            if not category_id:
                flash('Please select a category', 'danger')
                return render_template('add_budget.html', expense_categories=expense_categories)
            
            try:
                amount = float(amount_str)
                if amount <= 0:
                    flash('Amount must be greater than 0', 'danger')
                    return render_template('add_budget.html', expense_categories=expense_categories)
            except ValueError:
                flash('Please enter a valid amount', 'danger')
                return render_template('add_budget.html', expense_categories=expense_categories)
            
            # CHANGED: Use username instead of user_id
            existing_budget = Budget.query.filter_by(
                username=current_user.username,
                category_id=category_id
            ).first()
            
            if existing_budget:
                flash('A budget already exists for this category. Please edit the existing budget instead.', 'warning')
                return redirect(url_for('budgets.get_budgets'))

            # Get the category to use its name for the budget name
            category = Category.query.get(category_id)
            
            # CHANGED: Use username instead of user_id
            new_budget = Budget(
                username=current_user.username,  # CHANGED
                amount=amount,
                category_id=int(category_id),
                name=category.name if category else f"Budget for Category {category_id}"
            )

            db.session.add(new_budget)
            db.session.commit()
            flash('Budget added successfully!', 'success')
            return redirect(url_for('budgets.get_budgets'))

        return render_template(
            'add_budget.html',
            expense_categories=expense_categories
        )
    except Exception as e:
        flash(f"Error adding budget: {str(e)}", 'danger')
        return redirect(url_for('budgets.get_budgets'))

@budgets_bp.route('/edit/<int:budget_id>', methods=['GET', 'POST'])
@login_required
def edit_budget(budget_id):
    try:
        budget = Budget.query.get_or_404(budget_id)
        
        # CHANGED: Use username instead of user_id
        if budget.username != current_user.username:
            flash('You do not have permission to edit this budget', 'danger')
            return redirect(url_for('budgets.get_budgets'))
        
        if request.method == 'POST':
            amount_str = request.form.get('amount', '0.0')
            
            try:
                amount = float(amount_str)
                if amount <= 0:
                    flash('Amount must be greater than 0', 'danger')
                    return render_template('edit_budget.html', budget=budget)
            except ValueError:
                flash('Please enter a valid amount', 'danger')
                return render_template('edit_budget.html', budget=budget)
            
            budget.amount = amount
            db.session.commit()
            flash('Budget updated successfully!', 'success')
            return redirect(url_for('budgets.get_budgets'))
        
        return render_template('edit_budget.html', budget=budget)
    
    except Exception as e:
        flash(f"Error editing budget: {str(e)}", 'danger')
        return redirect(url_for('budgets.get_budgets'))

# Route to delete a budget
@budgets_bp.route('/delete/<int:budget_id>', methods=['POST'])
@login_required
def delete_budget(budget_id):
    try:
        budget = Budget.query.get_or_404(budget_id)

        # CHANGED: Use username instead of user_id
        if budget.username != current_user.username:
            flash('You do not have permission to delete this budget', 'danger')
            return redirect(url_for('budgets.get_budgets'))

        db.session.delete(budget)
        db.session.commit()
        flash('Budget deleted successfully!', 'success')
        return redirect(url_for('budgets.get_budgets'))
    
    except Exception as e:
        flash(f"Error deleting budget: {str(e)}", 'danger')
        return redirect(url_for('budgets.get_budgets'))