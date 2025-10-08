from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import requests
from auth import AuthManager, token_required
from database import DatabaseManager

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'

# Let CORS handle OPTIONS requests automatically
CORS(app, origins=["http://localhost:8000"], supports_credentials=True, 
     allow_headers=['Content-Type', 'Authorization'], 
     methods=['GET', 'POST', 'OPTIONS'])

auth_manager = AuthManager()
db_manager = DatabaseManager()

# Rasa server configuration
RASA_SERVER_URL = "http://localhost:5005"

@app.route('/api/login', methods=['POST'])
def login():
    """User login endpoint"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    auth_result = auth_manager.authenticate_user(username, password)
    if auth_result:
        return jsonify(auth_result), 200
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/chat', methods=['POST'])
@token_required
def chat():
    """Chat endpoint - sends message to Rasa and returns response"""
    data = request.get_json()
    message = data.get('message')
    session_id = data.get('session_id')
    
    if not message:
        return jsonify({'error': 'Message is required'}), 400
    
    if not session_id:
        session_id = str(uuid.uuid4())
        # Create chat session in database
        db_manager.create_chat_session(request.current_user['user_id'], session_id)
    
    try:
        print(f"Sending message to Rasa: {message}")  # Debug log
        
        # Send message to Rasa with increased timeout
        rasa_response = requests.post(
            f"{RASA_SERVER_URL}/webhooks/rest/webhook",
            json={
                "sender": session_id,
                "message": message,
                "metadata": {
                    "user_id": request.current_user['user_id'],
                    "username": request.current_user['username']
                }
            },
            timeout=30
        )
        
        print(f"Rasa response status: {rasa_response.status_code}")  # Debug log
        
        if rasa_response.status_code == 200:
            bot_responses = rasa_response.json()
            print(f"Bot responses: {bot_responses}")  # Debug log
            
            # Log user message
            db_manager.log_chat_message(session_id, message, "user")
            
            # Log bot responses
            for response in bot_responses:
                if 'text' in response:
                    db_manager.log_chat_message(session_id, response['text'], "bot")
            
            return jsonify({
                'session_id': session_id,
                'responses': bot_responses
            }), 200
        else:
            print(f"Rasa error response: {rasa_response.text}")
            return jsonify({'error': 'Failed to get response from chatbot'}), 500
            
    except requests.exceptions.Timeout:
        print("Timeout error - Rasa took too long to respond")
        return jsonify({'error': 'Chatbot response timeout'}), 504
    except requests.exceptions.ConnectionError:
        print("Connection error - Cannot reach Rasa server")
        return jsonify({'error': 'Cannot connect to chatbot service'}), 503
    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")
        return jsonify({'error': 'Chatbot service unavailable'}), 503

@app.route('/api/user/accounts', methods=['GET'])
@token_required
def get_user_accounts():
    """Get user's accounts"""
    user_id = request.current_user['user_id']
    accounts = db_manager.get_user_accounts(user_id)
    return jsonify(accounts), 200

@app.route('/api/user/transactions', methods=['GET'])
@token_required
def get_user_transactions():
    """Get user's recent transactions"""
    user_id = request.current_user['user_id']
    limit = request.args.get('limit', 10, type=int)
    transactions = db_manager.get_recent_transactions(user_id, limit)
    return jsonify(transactions), 200

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)