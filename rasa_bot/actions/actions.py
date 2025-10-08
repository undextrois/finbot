from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import sqlite3
import requests

class ActionCheckBalance(Action):

    def name(self) -> Text:
        return "action_check_balance"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        # Get user info from metadata
        metadata = tracker.latest_message.get('metadata', {})
        user_id = metadata.get('user_id')
        
        if not user_id:
            dispatcher.utter_message(text="I need you to be logged in to check your balance.")
            return []

        try:
            # Connect to database
            conn = sqlite3.connect('../backend/financial_bot.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get user's accounts
            cursor.execute("SELECT * FROM accounts WHERE user_id = ?", (user_id,))
            accounts = cursor.fetchall()
            
            if not accounts:
                dispatcher.utter_message(text="I couldn't find any accounts for you.")
                return []
            
            response = "Here are your account balances:\n\n"
            total_balance = 0
            
            for account in accounts:
                response += f"• {account['account_type'].title()} ({account['account_number']}): ${account['balance']:.2f}\n"
                total_balance += float(account['balance'])
            
            response += f"\nTotal Balance: ${total_balance:.2f}"
            
            dispatcher.utter_message(text=response)
            conn.close()
            
        except Exception as e:
            dispatcher.utter_message(text="Sorry, I encountered an error while checking your balance.")
            
        return []

class ActionGetRecentTransactions(Action):

    def name(self) -> Text:
        return "action_get_recent_transactions"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        metadata = tracker.latest_message.get('metadata', {})
        user_id = metadata.get('user_id')
        
        if not user_id:
            dispatcher.utter_message(text="I need you to be logged in to show your transactions.")
            return []

        try:
            conn = sqlite3.connect('../backend/financial_bot.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get user's accounts with transaction count
            cursor.execute('''
                SELECT a.*, COUNT(t.id) as transaction_count
                FROM accounts a
                LEFT JOIN transactions t ON a.id = t.account_id
                WHERE a.user_id = ?
                GROUP BY a.id
            ''', (user_id,))
            
            accounts = cursor.fetchall()
            
            if not accounts:
                dispatcher.utter_message(text="I couldn't find any accounts for you.")
                return []
            
            response = "Here's a summary of your accounts:\n\n"
            
            for account in accounts:
                response += f"🏦 {account['account_type'].title()} Account\n"
                response += f"   Account Number: {account['account_number']}\n"
                response += f"   Balance: ${account['balance']:.2f}\n"
                response += f"   Transactions: {account['transaction_count']}\n\n"
            
            dispatcher.utter_message(text=response)
            conn.close()
            
        except Exception as e:
            dispatcher.utter_message(text="Sorry, I encountered an error while fetching your account information.")
            
        return []


# Add these two missing actions to your actions.py file

class ActionProvideBudgetAdvice(Action):

    def name(self) -> Text:
        return "action_provide_budget_advice"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        metadata = tracker.latest_message.get('metadata', {})
        user_id = metadata.get('user_id')
        
        if not user_id:
            dispatcher.utter_message(text="I need you to be logged in to provide personalized budget advice.")
            return []

        try:
            conn = sqlite3.connect('../backend/financial_bot.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get user's total balance
            cursor.execute("SELECT SUM(balance) as total_balance FROM accounts WHERE user_id = ?", (user_id,))
            result = cursor.fetchone()
            total_balance = float(result['total_balance']) if result['total_balance'] else 0
            
            # Basic budget advice based on balance
            if total_balance < 1000:
                advice = """💰 **Budget Tips for Building Your Emergency Fund:**

• Start with small goals - save $25-50 per week
• Track your spending for one week to identify areas to cut
• Consider the 50/30/20 rule: 50% needs, 30% wants, 20% savings
• Look for subscription services you can cancel
• Cook at home more often - it can save $200+ per month"""
            
            elif total_balance < 5000:
                advice = """📊 **Budget Tips for Growing Your Savings:**

• You're doing great! Keep building that emergency fund
• Aim for 3-6 months of expenses in savings
• Consider automating your savings - set up automatic transfers
• Look into high-yield savings accounts for better returns
• Start thinking about investment goals for the future"""
            
            else:
                advice = """🎯 **Advanced Budget Tips:**

• You have a solid financial foundation!
• Consider investing in index funds or retirement accounts
• Review and optimize your investment portfolio
• Look into tax-advantaged accounts (401k, IRA)
• Consider working with a financial advisor for long-term planning
• Don't forget to treat yourself occasionally - you've earned it!"""

            dispatcher.utter_message(text=advice)
            conn.close()
            
        except Exception as e:
            dispatcher.utter_message(text="Here are some general budget tips: Track your expenses, set savings goals, and try the 50/30/20 budgeting rule!")
            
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
            conn = sqlite3.connect('../backend/financial_bot.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get detailed account information
            cursor.execute('''
                SELECT a.*, COUNT(t.id) as transaction_count, 
                       MAX(t.date) as last_transaction_date
                FROM accounts a
                LEFT JOIN transactions t ON a.id = t.account_id
                WHERE a.user_id = ?
                GROUP BY a.id
                ORDER BY a.account_type
            ''', (user_id,))
            
            accounts = cursor.fetchall()
            
            if not accounts:
                dispatcher.utter_message(text="I couldn't find any accounts for you.")
                return []
            
            response = "📋 **Your Account Information:**\n\n"
            total_balance = 0
            
            for account in accounts:
                response += f"🏦 **{account['account_type'].title()} Account**\n"
                response += f"   • Account Number: {account['account_number']}\n"
                response += f"   • Balance: ${account['balance']:.2f}\n"
                response += f"   • Total Transactions: {account['transaction_count']}\n"
                
                if account['last_transaction_date']:
                    response += f"   • Last Activity: {account['last_transaction_date']}\n"
                else:
                    response += f"   • Last Activity: No recent transactions\n"
                
                response += "\n"
                total_balance += float(account['balance'])
            
            response += f"💰 **Total Balance Across All Accounts: ${total_balance:.2f}**"
            
            dispatcher.utter_message(text=response)
            conn.close()
            
        except Exception as e:
            dispatcher.utter_message(text="Sorry, I encountered an error while fetching your account information.")
            
        return []