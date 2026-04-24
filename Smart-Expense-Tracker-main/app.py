from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from datetime import datetime
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Demo users (in production, use a database with hashed passwords)
users = {
    'admin': 'password123',
    'user': 'user123'
}

transactions = []
balance_data = {'total_income': 0, 'total_expense': 0, 'remaining': 0}

@app.route('/')
def index():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username', '')
        password = data.get('password', '')
        if username in users and users[username] == password:
            session['logged_in'] = True
            session['username'] = username
            return jsonify({'success': True})
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'success': False, 'message': 'Username and password required'}), 400
    
    if username in users:
        return jsonify({'success': False, 'message': 'Username already exists'}), 400
    
    users[username] = password
    return jsonify({'success': True, 'message': 'Account created successfully'})

@app.route('/add_transaction', methods=['POST'])
def add_transaction():
    data = request.get_json()
    transaction = {
        'id': len(transactions) + 1,
        'type': data['type'],
        'description': data['description'],
        'amount': float(data['amount']),
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    transactions.append(transaction)
    if data['type'] == 'income':
        balance_data['total_income'] += float(data['amount'])
    else:
        balance_data['total_expense'] += float(data['amount'])
    balance_data['remaining'] = balance_data['total_income'] - balance_data['total_expense']
    return jsonify({'success': True, 'transaction': transaction})

@app.route('/get_transactions', methods=['GET'])
def get_transactions():
    return jsonify({'transactions': transactions, 'balance': balance_data})

@app.route('/delete_transaction/<int:trans_id>', methods=['DELETE'])
def delete_transaction(trans_id):
    global transactions
    trans = next((t for t in transactions if t['id'] == trans_id), None)
    if trans:
        if trans['type'] == 'income':
            balance_data['total_income'] -= trans['amount']
        else:
            balance_data['total_expense'] -= trans['amount']
        balance_data['remaining'] = balance_data['total_income'] - balance_data['total_expense']
        transactions = [t for t in transactions if t['id'] != trans_id]
        return jsonify({'success': True})
    return jsonify({'success': False}), 404

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'message': 'Smart Expense Tracker is running'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
