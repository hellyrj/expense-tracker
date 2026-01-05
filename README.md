# Expense Tracker Web Application

A comprehensive personal finance management web application built with Flask that helps users track expenses, manage budgets, and gain financial insights.

## 📋 Features

### 🎯 Core Functionality
- **User Authentication**: Secure registration and login system with password hashing
- **Expense/Income Tracking**: Record financial transactions with categories and descriptions
- **Multi-Currency Support**: Track finances in different currencies with real-time exchange rates
- **Account Management**: Manage multiple accounts (Cash, Savings, Credit Cards, etc.)

### 📊 Financial Management
- **Budget Planning**: Set and monitor budgets for different expense categories
- **Financial Analysis**: Visual charts and graphs for income/expense trends
- **Category Management**: Customizable income and expense categories
- **Record Management**: Add, edit, delete, and view financial records

### 🤖 Smart Features
- **AI-Powered Insights**: Get personalized financial advice using HuggingFace AI models
- **Automated Analysis**: Generate spending patterns and financial health reports
- **Budget Alerts**: Notifications when approaching or exceeding budget limits

### 📈 Dashboard & Reporting
- **Interactive Dashboard**: Overview of financial health with key metrics
- **Detailed Reports**: Daily, weekly, monthly, and yearly financial summaries
- **Visual Charts**: Income vs. expense trends and category breakdowns

## 🏗️ Technology Stack

### Backend
- **Flask**: Python web framework
- **Flask-SQLAlchemy**: Database ORM
- **Flask-Login**: User session management
- **Flask-Bcrypt**: Password hashing
- **Flask-Migrate**: Database migrations
- **PostgreSQL**: Primary database
- **SQLAlchemy**: Database abstraction layer

### APIs & Services
- **Exchange Rate API**: Real-time currency conversion
- **HuggingFace API**: AI-powered financial insights
- **RESTful APIs**: Backend services for frontend interaction

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8+
- PostgreSQL
- Virtual Environment (recommended)

### Step-by-Step Setup

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd expense-tracker
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Configuration**
   - Install PostgreSQL
   - Create a database:
     ```sql
     CREATE DATABASE expense_tracker;
     CREATE USER flaskuser WITH PASSWORD 'armydec4';
     GRANT ALL PRIVILEGES ON DATABASE expense_tracker TO flaskuser;
     ```
   - Update database credentials in `config.py` if needed

5. **Environment Variables**
   Create a `.env` file:
   ```env
   SECRET_KEY=your-secret-key-here
   HUGGINGFACE_API_KEY=your-huggingface-api-key
   ```

6. **Initialize Database**
   ```bash
   flask db init
   flask db migrate
   flask db upgrade
   ```

7. **Run the Application**
   ```bash
   python run.py
   ```
   The application will be available at `http://localhost:5000`

## 📁 Project Structure

```
expense-tracker/
├── app/
│   ├── __init__.py          # Application factory
│   ├── authentication.py    # User auth routes
│   ├── dashboard.py         # Dashboard routes
│   ├── record.py           # Expense/income record routes
│   ├── budget.py           # Budget management routes
│   ├── categories.py       # Category management routes
│   ├── account.py          # Account management routes
│   ├── analysis.py         # Financial analysis routes
│   ├── ai_service.py       # AI-powered insights service
│   ├── models.py           # Database models
│   ├── utils.py           # Utility functions
│   └── templates/          # HTML templates
├── config.py              # Configuration settings
├── run.py                # Application entry point
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## 🗄️ Database Models

### User (`User`)
- Basic user information and authentication
- Financial summary calculation methods

### Record (`Record`)
- Individual financial transactions
- Income and expense tracking
- Category and account associations

### Budget (`Budget`)
- Budget planning for categories
- Spending tracking and alerts
- Remaining budget calculations

### Category (`Category`)
- Income and expense categories
- User-specific customization
- Default category creation

### Account (`Account`)
- Financial accounts (Cash, Savings, Cards)
- Balance tracking and updates
- Default account creation

### Analysis (`Analysis`)
- Financial analysis data storage
- Chart data generation
- Period-based aggregation

### Setting (`Setting`)
- User preferences
- Currency settings

## 🔐 Authentication System

- Secure password hashing with bcrypt
- Session management with Flask-Login
- Protected routes with `@login_required` decorator
- User-specific data isolation

## 💰 Currency Support

- Real-time exchange rates via ExchangeRate-API
- User-selectable base currency
- Automatic currency conversion tracking

## 🤖 AI Integration

- Uses HuggingFace API for financial insights
- Free AI models for budget recommendations
- Fallback to rule-based insights when AI is unavailable
- Personalized financial advice based on spending patterns

## 📊 API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/logout` - User logout
- `GET /auth/profile` - User profile

### Records
- `POST /record/add` - Add new record
- `POST /record/update/<id>` - Update record
- `POST /record/delete/<id>` - Delete record
- `GET /record/view` - View all records
- `GET /record/summary` - Financial summary

### Budgets
- `GET /budgets` - View all budgets
- `POST /budgets/add` - Add new budget
- `POST /budgets/edit/<id>` - Edit budget
- `POST /budgets/delete/<id>` - Delete budget

### Analysis
- `GET /analysis` - Analysis dashboard
- `GET /api/analysis/<period>` - Chart data
- `GET /api/ai-insights` - AI financial insights

## 🔧 Configuration

The application supports multiple environments:

### Development
- Debug mode enabled
- Local PostgreSQL database
- Detailed error messages

### Production
- Debug mode disabled
- Secure session cookies
- Environment-specific database

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Verify PostgreSQL is running
   - Check database credentials in `config.py`
   - Ensure user has proper permissions

2. **Migration Errors**
   - Delete migration directory and reinitialize
   - Check for model conflicts
   - Ensure all models are imported in `models.py`

3. **AI Service Not Working**
   - Check HuggingFace API key
   - Verify internet connection
   - Review fallback mechanism in `ai_service.py`

4. **Currency API Issues**
   - Verify API key in `utils.py`
   - Check internet connectivity
   - API fallback returns empty list

## 📝 Code Style & Best Practices

- Follows PEP 8 guidelines
- Modular structure with blueprints
- Proper error handling and logging
- SQL injection prevention with SQLAlchemy
- Password security with bcrypt hashing

## 🔒 Security Features

- Password hashing with bcrypt
- SQL injection protection
- CSRF protection (to be implemented)
- Session security
- Input validation and sanitization


## 📈 Future Enhancements

### Planned Features
1. **Mobile App** - React Native frontend
2. **Email Notifications** - Budget alerts and reports
3. **Data Export** - CSV/PDF reports
4. **Recurring Transactions** - Automated billing
5. **Investment Tracking** - Portfolio management
6. **Multi-User Support** - Family/household accounts
7. **OCR Receipt Scanning** - Automatic expense entry
8. **Financial Goals** - Savings targets and tracking

### Technical Improvements
1. **Caching** - Redis integration for performance
2. **Background Jobs** - Celery for async tasks
3. **WebSocket** - Real-time updates
4. **Testing Suite** - Comprehensive unit/integration tests
5. **CI/CD Pipeline** - Automated testing and deployment

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### Development Guidelines
- Write clear commit messages
- Update documentation
- Add comments for complex logic
- Follow existing code style


---

**Note**: This is a development project. For production use, ensure proper security measures, SSL certificates, and regular backups are implemented.