# Create a new file: analysis.py
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from .models import Analysis, Record, User
from datetime import datetime, timedelta
import json
import os

# Import the AI service classes directly
try:
    from .ai_service import AIService, FreeAIService
except ImportError:
    # Fallback if AI service is not available
    class FreeAIService:
        def generate_insights(self, financial_data):
            return get_fallback_insights()

analysis_bp = Blueprint('analysis', __name__)

def get_financial_summary(user_id):
    """Get financial data for AI analysis"""
    user = User.query.get(user_id)
    records = Record.query.filter_by(username=user.username).all()
    
    total_income = sum(r.total_income for r in records)
    total_expenses = sum(r.total_expense for r in records)
    savings_rate = ((total_income - total_expenses) / total_income * 100) if total_income > 0 else 0
    
    # Get top categories
    category_spending = {}
    for record in records:
        if record.total_expense > 0 and record.category:
            category_name = record.category.name
            category_spending[category_name] = category_spending.get(category_name, 0) + record.total_expense
    
    top_categories = sorted(category_spending.items(), key=lambda x: x[1], reverse=True)[:3]
    
    return {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'savings_rate': savings_rate,
        'top_categories': [cat[0] for cat in top_categories],
        'net_worth_trend': 'positive' if savings_rate > 0 else 'negative'
    }

def get_fallback_insights():
    """Fallback insights when AI fails"""
    return [
        {
            'type': 'info',
            'title': 'Financial Wellness',
            'message': 'Tracking your finances is the first step toward financial freedom.',
            'suggestion': 'Continue monitoring your income and expenses regularly'
        }
    ]

@analysis_bp.route('/api/ai-insights')
@login_required
def get_ai_insights():
    """Get AI-powered financial insights"""
    try:
        # Get financial data for AI analysis
        financial_data = get_financial_summary(current_user.id)
        
        # Use the free AI service
        ai_service = FreeAIService()
        insights = ai_service.generate_insights(financial_data)
        
        return jsonify({
            'success': True,
            'insights': insights,
            'source': 'AI Analysis'
        })
        
    except Exception as e:
        print(f"AI Insights Error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'insights': get_fallback_insights()
        }), 500


@analysis_bp.route('/analysis')
@login_required
def analysis_dashboard():
    return render_template('analysis.html')

# In analysis.py - Update the routes
@analysis_bp.route('/api/analysis/<period>')
@login_required
def get_analysis_data(period):
    """API endpoint to get analysis data for charts"""
    try:
        print(f"Generating analysis for period: {period}, user: {current_user.id}")
        
        # Calculate date range based on period
        end_date = datetime.now()
        if period == 'daily':
            start_date = end_date - timedelta(days=30)
        elif period == 'weekly':
            start_date = end_date - timedelta(weeks=12)
        elif period == 'monthly':
            start_date = end_date - timedelta(days=365)
        elif period == 'yearly':
            start_date = end_date - timedelta(days=365*3)
        else:
            start_date = end_date - timedelta(days=365)

        print(f"Date range: {start_date} to {end_date}")

        # Generate fresh analysis
        analysis = Analysis.generate_analysis(
            user_id=current_user.id,
            period_type=period,
            start_date=start_date,
            end_date=end_date
        )
        
        if analysis:
            print(f"Analysis generated successfully with {len(analysis.income_data)} income periods")
            chart_data = analysis.get_chart_data()
            return jsonify({
                'success': True,
                'data': chart_data,
                'period': period
            })
        else:
            print("No analysis data generated")
            return jsonify({'success': False, 'error': 'No data available'})
    
    except Exception as e:
        print(f"Error in get_analysis_data: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@analysis_bp.route('/api/spending_insights')
@login_required
def get_spending_insights():
    """Get basic spending insights"""
    try:
        user = User.query.get(current_user.id)
        records = Record.query.filter_by(username=user.username).all()
        
        total_income = sum(r.total_income for r in records)
        total_expenses = sum(r.total_expense for r in records)
        net_savings = total_income - total_expenses
        
        # Category breakdown
        category_expenses = {}
        for record in records:
            if record.total_expense > 0 and record.category:
                category_name = record.category.name
                category_expenses[category_name] = category_expenses.get(category_name, 0) + record.total_expense
        
        # Basic insights
        insights = {
            'total_income': total_income,
            'total_expenses': total_expenses,
            'net_savings': net_savings,
            'savings_rate': (net_savings / total_income * 100) if total_income > 0 else 0,
            'top_spending_category': max(category_expenses.items(), key=lambda x: x[1]) if category_expenses else None,
            'category_breakdown': category_expenses
        }
        
        return jsonify(insights)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500