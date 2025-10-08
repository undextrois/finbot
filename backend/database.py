import sqlite3
import bcrypt
from datetime import datetime, timedelta
import random

class DatabaseManager:
    def __init__(self, db_path="financial_bot.db"):
        self.db_path = db_path
        self.init_database()
        
    def init_database(self):
        """Initialize database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT,
                full_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Accounts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                account_type TEXT NOT NULL,
                balance DECIMAL(10,2) NOT NULL,
                account_number TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER,
                transaction_type TEXT NOT NULL,
                amount DECIMAL(10,2) NOT NULL,
                description TEXT,
                category TEXT,
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts (id)
            )
        ''')
        
        # Chat sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_id TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Chat messages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                message TEXT NOT NULL,
                sender TEXT NOT NULL,
                intent TEXT,
                confidence DECIMAL(3,2),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES chat_sessions (session_id)
            )
        ''')
        
        conn.commit()
        
        # Insert sample data
        self._insert_sample_data(cursor)
        conn.commit()
        conn.close()
        
    def _insert_sample_data(self, cursor):
        """Insert sample users and data for POC"""
        
        # Check if sample data already exists
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] > 0:
            return
            
        # Sample users
        users_data = [
            ('demo_user', bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt()), 'demo@example.com', 'Demo User'),
            ('john_doe', bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt()), 'john@example.com', 'John Doe'),
        ]
        
        cursor.executemany('''
            INSERT INTO users (username, password_hash, email, full_name) 
            VALUES (?, ?, ?, ?)
        ''', users_data)
        
        # Sample accounts
        accounts_data = [
            (1, 'checking', 2500.75, 'CHK001234'),
            (1, 'savings', 15000.00, 'SAV001234'),
            (2, 'checking', 1200.50, 'CHK001235'),
        ]
        
        cursor.executemany('''
            INSERT INTO accounts (user_id, account_type, balance, account_number) 
            VALUES (?, ?, ?, ?)
        ''', accounts_data)
        
        # Sample transactions
        transactions = []
        categories = ['Food', 'Transportation', 'Entertainment', 'Utilities', 'Shopping', 'Healthcare']
        
        for i in range(20):
            account_id = random.choice([1, 2, 3])
            amount = round(random.uniform(10, 500), 2)
            transaction_type = 'debit' if random.random() > 0.2 else 'credit'
            category = random.choice(categories)
            description = f"Transaction {i+1} - {category}"
            
            # Generate random dates in the last 30 days
            days_ago = random.randint(0, 30)
            transaction_date = datetime.now() - timedelta(days=days_ago)
            
            transactions.append((account_id, transaction_type, amount, description, category, transaction_date))
        
        cursor.executemany('''
            INSERT INTO transactions (account_id, transaction_type, amount, description, category, transaction_date) 
            VALUES (?, ?, ?, ?, ?, ?)
        ''', transactions)

    def get_user_by_username(self, username):
        """Get user by username"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        
        return dict(user) if user else None
    
    def get_user_accounts(self, user_id):
        """Get all accounts for a user"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM accounts WHERE user_id = ?", (user_id,))
        accounts = cursor.fetchall()
        conn.close()
        
        return [dict(account) for account in accounts]
    
    def get_recent_transactions(self, user_id, limit=10):
        """Get recent transactions for a user"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.*, a.account_type, a.account_number
            FROM transactions t
            JOIN accounts a ON t.account_id = a.id
            WHERE a.user_id = ?
            ORDER BY t.transaction_date DESC
            LIMIT ?
        ''', (user_id, limit))
        
        transactions = cursor.fetchall()
        conn.close()
        
        return [dict(transaction) for transaction in transactions]
    
    def create_chat_session(self, user_id, session_id):
        """Create a new chat session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO chat_sessions (user_id, session_id) 
            VALUES (?, ?)
        ''', (user_id, session_id))
        
        conn.commit()
        conn.close()
    
    def log_chat_message(self, session_id, message, sender, intent=None, confidence=None):
        """Log chat message"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO chat_messages (session_id, message, sender, intent, confidence) 
            VALUES (?, ?, ?, ?, ?)
        ''', (session_id, message, sender, intent, confidence))
        
        conn.commit()
        conn.close()

if __name__ == "__main__":
    # Initialize database when run directly
    print("Initializing database...")
    db = DatabaseManager()
    print("Database initialized successfully!")