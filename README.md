# SMARTI&E Financial Chatbot

A proof of concept for a financial chatbot built with Rasa, Flask, and a modern web frontend.

## 🚀 Features

- **Authentication System**: Secure login with JWT tokens
- **Natural Language Understanding**: Powered by Rasa for intent recognition
- **Financial Operations**: 
  - Check account balances
  - View transaction history  
  - Get personalized budget advice
  - Account information overview
- **Responsive Design**: Mobile-friendly web interface
- **Real-time Chat**: WebSocket-like experience with typing indicators
- **Extensible Architecture**: Easy to add new intents and external API integrations

## 📋 Prerequisites

- Python 3.10.10
- Node.js (optional, for frontend development)
- SQLite3

## 🛠️ Installation & Setup

### 1. Clone and Setup Environment

```bash
git clone <repository-url>
cd smartchat

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r backend/requirements.txt
```

### 3. Initialize Database

```bash
cd backend
python database.py
cd ..
```

### 4. Train Rasa Model

```bash
cd rasa_bot
rasa train
cd ..
```

### 5. Running the Demo Program
  You have 2 options to run the program 
#### Option A:  Run in your terminal window
```bash
.\start_all.bat
```
#### Option B: Manually running each services
#### Terminal 1: Rasa Action Server
```bash
cd rasa_bot
rasa run actions --port 5055
```

#### Terminal 2: Rasa Core Server
```bash
cd rasa_bot
rasa run --enable-api --cors "*" --port 5005
```

#### Terminal 3: Flask Backend
```bash
cd backend
python app.py
```

### 6. Access the Application

Open `frontend/index.html` in your web browser, or serve it using a local server:

```bash
# Optional: Serve frontend with Python
cd frontend
python -m http.server 8000
# Then visit http://localhost:8000
```

## 🔐 Demo Credentials

- **Username**: `demo_user` | **Password**: `password123`
- **Username**: `john_doe` | **Password**: `password123`

## 📡 API Endpoints

### Authentication
- `POST /api/login` - User authentication
- Headers: `Content-Type: application/json`

### Chat
- `POST /api/chat` - Send message to chatbot
- Headers: `Authorization: Bearer <token>`

### User Data
- `GET /api/user/accounts` - Get user accounts
- `GET /api/user/transactions?limit=10` - Get recent transactions
- Headers: `Authorization: Bearer <token>`

## 🧠 Supported Intents

- **greet**: Hello, hi, good morning
- **check_balance**: Check account balance, show balance
- **recent_transactions**: Show recent transactions, transaction history
- **budget_advice**: Budget tips, financial advice, money saving tips
- **account_info**: Show accounts, account information
- **help**: What can you do, help me
- **goodbye**: Bye, goodbye, see you later

## 🔧 Extensibility Features

### Adding New Intents

1. **Update NLU Data** (`rasa_bot/data/nlu.yml`):
```yaml
- intent: new_intent
  examples: |
    - example phrase 1
    - example phrase 2
```

2. **Add Stories** (`rasa_bot/data/stories.yml`):
```yaml
- story: new intent story
  steps:
  - intent: new_intent
  - action: action_new_intent
```

3. **Create Action** (`rasa_bot/actions/actions.py`):
```python
class ActionNewIntent(Action):
    def name(self) -> Text:
        return "action_new_intent"
        
    def run(self, dispatcher, tracker, domain):
        # Your logic here
        dispatcher.utter_message(text="Response message")
        return []
```

4. **Update Domain** (`rasa_bot/domain.yml`):
```yaml
actions:
  - action_new_intent
```

### Integrating External APIs

Modify action classes to call external services:

```python
import requests

class ActionCheckBalance(Action):
    def run(self, dispatcher, tracker, domain):
        user_id = tracker.latest_message.get('metadata', {}).get('user_id')
        
        # Call external banking API
        response = requests.get(
            f"https://api.bank.com/accounts/{user_id}",
            headers={"Authorization": "Bearer <api_token>"}
        )
        
        if response.ok:
            data = response.json()
            balance = data['balance']
            dispatcher.utter_message(text=f"Your balance is ${balance}")
        
        return []
```

### Adding ML Models

Integrate Hugging Face models for enhanced NLP:

```python
from transformers import pipeline

class ActionSentimentAnalysis(Action):
    def __init__(self):
        self.sentiment_analyzer = pipeline("sentiment-analysis")
    
    def run(self, dispatcher, tracker, domain):
        user_message = tracker.latest_message['text']
        sentiment = self.sentiment_analyzer(user_message)[0]
        
        if sentiment['label'] == 'NEGATIVE':
            dispatcher.utter_message(text="I sense you might be frustrated. How can I help?")
        
        return []
```

## 📁 Project Structure

```
SmartChat/
├── rasa_bot/              # Rasa configuration and training data
│   ├── data/              # NLU, stories, and rules
│   ├── actions/           # Custom action implementations
│   ├── config.yml         # Rasa pipeline configuration
│   ├── domain.yml         # Domain definition
│   └── endpoints.yml      # Action server endpoints
├── frontend/              # Web interface
│   ├── index.html         # Landing page
│   ├── login.html         # Authentication page
│   ├── chat.html          # Chat interface
│   ├── styles.css         # Styling
│   └── script.js          # Frontend JavaScript
├── backend/               # Flask API server
│   ├── app.py             # Main application
│   ├── database.py        # Database management
│   ├── auth.py            # Authentication logic
│   └── requirements.txt   # Python dependencies
└── README.md
```

## 🎯 Future Enhancements

1. **Real-time Notifications**: WebSocket implementation
2. **Voice Interface**: Speech-to-text integration
3. **Advanced Analytics**: Spending pattern analysis
4. **Multi-language Support**: Internationalization
5. **Mobile App**: React Native or Flutter implementation
6. **Advanced Security**: OAuth2, rate limiting
7. **Microservices**: Break down into smaller services

## 🐛 Troubleshooting

### Common Issues

1. **Rasa server not starting**:
   - Check Python version (3.8+ required)
   - Ensure all dependencies are installed
   - Try: `rasa --version` to verify installation

2. **Database connection errors**:
   - Ensure SQLite database is created: `python backend/database.py`
   - Check file permissions

3. **CORS errors**:
   - Ensure Rasa is started with `--cors "*"`
   - Check Flask-CORS configuration

4. **Authentication failures**:
   - Verify demo credentials
   - Check JWT token expiration (24 hours)

### Logs and Debugging

- Rasa logs: Check terminal output when running `rasa run`
- Flask logs: Available in backend terminal
- Browser console: Check for JavaScript errors
- Database queries: Enable SQLite logging if needed
- Test API problems via Invoke-RestMethod -Uri "http://localhost:5005/webhooks/rest/webhook" -Method Post -ContentType "application/json" -Body '{"sender": "test", "message": "hello"}'

## 📝 License

SMARTI&E Financial AI Project for AIDI1011 Course @ Georgian College

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and test
4. Submit a pull request

## 📞 Support

For questions or issues, please check:
- Rasa documentation: https://rasa.com/docs/
- Flask documentation: https://flask.palletsprojects.com/
- SQLite documentation: https://sqlite.org/docs.html
```

## 🎉 Summary

This SMARTI&E Financial AI Project provides a complete financial chatbot system with:

✅ **Authentication & Security**: JWT-based auth with SQLite storage  
✅ **Conversational AI**: Rasa-powered NLU with custom actions  
✅ **Modern Frontend**: Responsive web interface with real-time chat  
✅ **Financial Features**: Balance checking, transactions, budget advice  
✅ **Extensible Architecture**: Easy to add new intents, APIs, and ML models  
✅ **Production-Ready Structure**: Proper separation of concerns and scalable design

The system is designed to be easily extensible - you can plug in real banking APIs, add more sophisticated ML models, or integrate with external financial data providers. The modular architecture makes it simple to enhance and scale as needed.backend/financial_bot.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get recent transactions
            cursor.execute('''
                SELECT t.*, a.account_type, a.account_number
                FROM transactions t
                JOIN accounts a ON t.account_id = a.id
                WHERE a.user_id = ?
                ORDER BY t.transaction_date DESC
                LIMIT 5
            ''', (user_id,))
            
            transactions = cursor.fetchall()
            
            if not transactions:
                dispatcher.utter_message(text="I couldn't find any recent transactions.")
                return []
            
            response = "Here are your 5 most recent transactions:\n\n"
            
            for transaction in transactions:
                sign = "-" if transaction['transaction_type'] == 'debit' else "+"
                response += f"• {sign}${transaction['amount']:.2f} - {transaction['description']} ({transaction['category']})\n"
                response += f"  Account: {transaction['account_type'].title()}\n\n"
            
            dispatcher.utter_message(text=response)
            conn.close()
            
        except Exception as e:
            dispatcher.utter_message(text="Sorry, I encountered an error while fetching your transactions.")
            
        return []

class ActionProvideBudgetAdvice(Action):

    def name(self) -> Text:
        return "action_provide_budget_advice"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        metadata = tracker.latest_message.get('metadata', {})
        user_id = metadata.get('user_id')
        
        # Provide personalized advice if user is logged in
        if user_id:
            try:
                conn = sqlite3.connect('../backend/financial_bot.db')
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Analyze spending patterns
                cursor.execute('''
                    SELECT category, SUM(amount) as total_spent
                    FROM transactions t
                    JOIN accounts a ON t.account_id = a.id
                    WHERE a.user_id = ? AND t.transaction_type = 'debit'
                    AND t.transaction_date >= date('now', '-30 days')
                    GROUP BY category
                    ORDER BY total_spent DESC
                    LIMIT 3
                ''', (user_id,))
                
                top_categories = cursor.fetchall()
                
                if top_categories:
                    response = "Based on your recent spending, here's some personalized advice:\n\n"
                    response += f"Your top spending category is {top_categories[0]['category']} (${top_categories[0]['total_spent']:.2f} this month).\n\n"
                    
                    # Category-specific advice
                    category_advice = {
                        'Food': "Consider meal planning and cooking at home more often to reduce food expenses.",
                        'Transportation': "Look into carpooling, public transport, or combining errands to save on transportation costs.",
                        'Entertainment': "Set a monthly entertainment budget and look for free or low-cost activities.",
                        'Shopping': "Try the 24-hour rule - wait a day before making non-essential purchases.",
                        'Utilities': "Consider energy-saving measures to reduce utility bills."
                    }
                    
                    advice = category_advice.get(top_categories[0]['category'], 
                                               "Try to set a monthly budget for this category and track your spending.")
                    
                    response += advice + "\n\n"
                else:
                    response = "Here are some general budgeting tips:\n\n"
                
                conn.close()
                
            except Exception:
                response = "Here are some general budgeting tips:\n\n"
        else:
            response = "Here are some general budgeting tips:\n\n"
        
        # Add general advice
        general_tips = [
            "📊 Follow the 50/30/20 rule: 50% needs, 30% wants, 20% savings",
            "🎯 Set specific financial goals and track your progress",
            "💡 Use budgeting apps to monitor your spending",
            "🏦 Build an emergency fund of 3-6 months' expenses",
            "📱 Review your subscriptions monthly and cancel unused ones"
        ]
        
        response += "\n".join(general_tips)
        
        dispatcher.utter_message(text=response)
        return []

class ActionGetAccountInfo(Action):

    def name(self) -> Text:
        return "action_get_account_info"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        metadata = tracker.latest_message.get('metadata', {})
        user_id = metadata.get('user_id')
        
        if not user_id:
            dispatcher.utter_message(text="I need you to be logged in to show your account information.")
            return []

        try:
            conn = sqlite3.connect('../




