# ai_service.py
import requests
import json
import os
from flask import current_app

class AIService:
    def __init__(self):
        self.api_key = os.getenv('HUGGINGFACE_API_KEY')
        self.base_url = "https://api-inference.huggingface.co/models"
    
    def generate_financial_insights(self, financial_data):
        """Generate AI-powered financial insights using free models"""
        try:
            # Use a good financial model - Microsoft's DialoGPT is free and decent
            model = "microsoft/DialoGPT-large"
            url = f"{self.base_url}/{model}"
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            prompt = self._create_financial_prompt(financial_data)
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 200,
                    "temperature": 0.7,
                    "do_sample": True,
                    "return_full_text": False
                }
            }
            
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return self._parse_ai_response(result[0]['generated_text'])
                else:
                    return self._get_fallback_insights(financial_data)
            else:
                print(f"AI API Error: {response.status_code} - {response.text}")
                return self._get_fallback_insights(financial_data)
                
        except Exception as e:
            print(f"AI Service Error: {str(e)}")
            return self._get_fallback_insights(financial_data)
    
    def _create_financial_prompt(self, data):
        """Create a detailed prompt for financial analysis"""
        return f"""
        Act as a friendly financial advisor. Analyze this financial data and provide 3 concise, actionable insights in bullet points:
        
        INCOME: ${data.get('total_income', 0):.2f} monthly
        EXPENSES: ${data.get('total_expenses', 0):.2f} monthly  
        SAVINGS RATE: {data.get('savings_rate', 0):.1f}%
        TOP SPENDING CATEGORIES: {data.get('top_categories', [])}
        NET WORTH TREND: {data.get('net_worth_trend', 'stable')}
        
        Focus on:
        1. Spending patterns and potential savings
        2. Savings optimization
        3. Financial health improvements
        
        Format response as bullet points starting with •
        """
    
    def _parse_ai_response(self, response_text):
        """Parse AI response into structured insights"""
        insights = []
        lines = response_text.split('\n')
        
        for line in lines:
            line = line.strip()
            if line.startswith('•') or line.startswith('-'):
                # Clean up the bullet point
                insight_text = line[1:].strip()
                if insight_text and len(insight_text) > 10:  # Meaningful content
                    insights.append(self._categorize_insight(insight_text))
        
        # If we didn't get good insights, use fallback
        if not insights:
            return self._get_fallback_insights({})
        
        return insights[:3]  # Return top 3 insights
    
    def _categorize_insight(self, insight_text):
        """Categorize insight type based on content"""
        insight_text = insight_text.lower()
        
        if any(word in insight_text for word in ['great', 'excellent', 'good job', 'well done', 'positive']):
            insight_type = 'success'
        elif any(word in insight_text for word in ['warning', 'careful', 'high', 'reduce', 'cut back', 'overspending']):
            insight_type = 'warning'
        else:
            insight_type = 'info'
        
        return {
            'type': insight_type,
            'title': self._generate_title(insight_text),
            'message': insight_text,
            'suggestion': self._generate_suggestion(insight_text)
        }
    
    def _generate_title(self, insight_text):
        """Generate a title from insight text"""
        words = insight_text.split()[:4]  # First 4 words
        return ' '.join(words).title() + '...'
    
    def _generate_suggestion(self, insight_text):
        """Generate a suggestion based on insight"""
        # Simple rule-based suggestions
        if 'savings' in insight_text.lower():
            return "Consider automating your savings transfers"
        elif 'spending' in insight_text.lower():
            return "Review your budget and identify areas to reduce expenses"
        elif 'income' in insight_text.lower():
            return "Explore ways to increase your income streams"
        else:
            return "Continue monitoring your financial health regularly"
    
    def _get_fallback_insights(self, financial_data):
        """Fallback insights when AI is unavailable"""
        return [
            {
                'type': 'info',
                'title': 'Track Your Spending',
                'message': 'Regular monitoring helps identify spending patterns and opportunities to save.',
                'suggestion': 'Review your expenses weekly'
            },
            {
                'type': 'info', 
                'title': 'Build Emergency Fund',
                'message': 'Aim to save 3-6 months of living expenses for financial security.',
                'suggestion': 'Set up automatic transfers to savings'
            },
            {
                'type': 'info',
                'title': 'Set Financial Goals',
                'message': 'Clear goals help maintain financial discipline and motivation.',
                'suggestion': 'Define specific short-term and long-term financial targets'
            }
        ]

# Alternative: Use a simpler model that's always available
class FreeAIService:
    """A simpler AI service using different free models"""
    
    def generate_insights(self, financial_data):
        """Try multiple free models"""
        models_to_try = [
            "microsoft/DialoGPT-medium",
            "facebook/blenderbot-400M-distill",
            "microsoft/DialoGPT-small"
        ]
        
        for model in models_to_try:
            try:
                insights = self._try_model(model, financial_data)
                if insights:
                    return insights
            except:
                continue
        
        # If all models fail, use rule-based insights
        return self._get_rule_based_insights(financial_data)
    
    def _try_model(self, model, financial_data):
        """Try a specific model"""
        url = f"https://api-inference.huggingface.co/models/{model}"
        headers = {"Authorization": f"Bearer {os.getenv('HUGGINGFACE_API_KEY')}"}
        
        prompt = f"Give 2 financial tips for someone with ${financial_data.get('total_income', 0)} income and ${financial_data.get('total_expenses', 0)} expenses. Keep it brief."
        
        response = requests.post(url, headers=headers, json={"inputs": prompt})
        
        if response.status_code == 200:
            result = response.json()
            return self._parse_simple_response(result)
        return None
    
    def _parse_simple_response(self, result):
        """Parse simple AI response"""
        if isinstance(result, list) and len(result) > 0:
            text = result[0].get('generated_text', '')
            return [{
                'type': 'info',
                'title': 'AI Financial Tip',
                'message': text[:150] + '...' if len(text) > 150 else text,
                'suggestion': 'Consider implementing this advice'
            }]
        return None
    
    def _get_rule_based_insights(self, financial_data):
        """Rule-based fallback insights"""
        insights = []
        income = financial_data.get('total_income', 0)
        expenses = financial_data.get('total_expenses', 0)
        savings_rate = financial_data.get('savings_rate', 0)
        
        if savings_rate < 20:
            insights.append({
                'type': 'warning',
                'title': 'Boost Your Savings',
                'message': f'Your savings rate is {savings_rate:.1f}%. Aim for 20% for better financial health.',
                'suggestion': 'Automate transfers to savings account'
            })
        
        if expenses > income * 0.8:
            insights.append({
                'type': 'warning',
                'title': 'High Spending Alert',
                'message': 'Your expenses are high relative to your income.',
                'suggestion': 'Review and categorize your spending'
            })
        
        insights.append({
            'type': 'info',
            'title': 'Financial Health',
            'message': 'Regular tracking leads to better financial decisions.',
            'suggestion': 'Check your analytics weekly'
        })
        
        return insights