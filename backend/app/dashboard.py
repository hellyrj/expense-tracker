# Add these routes to your dashboard.py file

from flask import Blueprint, jsonify, render_template
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from sqlalchemy import func
from .models import Record, Analysis, Category, Budget, Account, User

dashboard_routes = Blueprint('dashboard_routes', __name__)

@dashboard_routes.route('/dashboard')
@login_required
def dashboard():
    records = Record.get_by_user(current_user.username)
    summary = Record.get_summary_by_user(current_user.username)
    analysis = Analysis.get_chart_by_user(current_user.id)
    
    # Get budgets for the current user
    budgets = Budget.query.filter_by(username=current_user.username).all()
    
    # Calculate budget summary
    budget_summary = {
        'total_budget': sum(budget.amount for budget in budgets),
        'total_spent': sum(budget.get_spent_amount() for budget in budgets),
        'total_remaining': sum(budget.get_remaining_budget() for budget in budgets),
        'budget_count': len(budgets)
    }
    
    # Get the latest analysis or generate one if none exists
    analysis_data = None
    if analysis:
        # Use the most recent analysis
        latest_analysis = analysis[-1]
        analysis_data = latest_analysis.get_chart_data()
    else:
        # Generate new analysis if none exists
        new_analysis = Analysis.generate_analysis(current_user.id)
        if new_analysis:
            analysis_data = new_analysis.get_chart_data()
    
    return render_template('dashboard.html', 
                         summary=summary, 
                         records=records, 
                         analysis=analysis_data,
                         budgets=budgets,
                         budget_summary=budget_summary)