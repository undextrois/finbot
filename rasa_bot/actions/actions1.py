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