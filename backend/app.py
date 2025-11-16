from flask import Flask, request, jsonify
from flask_cors import CORS
import jwt
import datetime
from functools import wraps
import os
from database import init_db, get_db

app = Flask(__name__)
CORS(app)

SECRET_KEY = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')

init_db()

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token.split(' ')[1]
            data = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            current_user = data['email']
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Invalid token'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Email and password are required'}), 400
    
    email = data['email']
    password = data['password']
    
    if email == 'admin@example.com' and password == 'admin123':
        token = jwt.encode({
            'email': email,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, SECRET_KEY, algorithm='HS256')
        
        return jsonify({
            'token': token,
            'email': email,
            'message': 'Login successful'
        }), 200
    
    return jsonify({'message': 'Invalid credentials'}), 401

@app.route('/api/leads', methods=['GET'])
@token_required
def get_leads(current_user):
    db = get_db()
    cursor = db.cursor()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '', type=str)
    
    offset = (page - 1) * per_page
    
    if search:
        cursor.execute('''
            SELECT * FROM leads 
            WHERE name LIKE ? OR email LIKE ? OR phone LIKE ?
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        ''', (f'%{search}%', f'%{search}%', f'%{search}%', per_page, offset))
        leads = cursor.fetchall()
        
        cursor.execute('''
            SELECT COUNT(*) FROM leads 
            WHERE name LIKE ? OR email LIKE ? OR phone LIKE ?
        ''', (f'%{search}%', f'%{search}%', f'%{search}%'))
        total = cursor.fetchone()[0]
    else:
        cursor.execute('SELECT * FROM leads ORDER BY created_at DESC LIMIT ? OFFSET ?', (per_page, offset))
        leads = cursor.fetchall()
        
        cursor.execute('SELECT COUNT(*) FROM leads')
        total = cursor.fetchone()[0]
    
    leads_list = []
    for lead in leads:
        leads_list.append({
            'id': lead[0],
            'name': lead[1],
            'email': lead[2],
            'phone': lead[3],
            'status': lead[4],
            'created_at': lead[5]
        })
    
    return jsonify({
        'leads': leads_list,
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page
    }), 200

@app.route('/api/leads', methods=['POST'])
@token_required
def create_lead(current_user):
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('email'):
        return jsonify({'message': 'Name and email are required'}), 400
    
    name = data['name']
    email = data['email']
    phone = data.get('phone', '')
    status = data.get('status', 'New')
    
    if status not in ['New', 'In Progress', 'Converted']:
        return jsonify({'message': 'Invalid status'}), 400
    
    db = get_db()
    cursor = db.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO leads (name, email, phone, status)
            VALUES (?, ?, ?, ?)
        ''', (name, email, phone, status))
        db.commit()
        
        lead_id = cursor.lastrowid
        
        return jsonify({
            'message': 'Lead created successfully',
            'lead': {
                'id': lead_id,
                'name': name,
                'email': email,
                'phone': phone,
                'status': status
            }
        }), 201
    except Exception as e:
        db.rollback()
        return jsonify({'message': f'Error creating lead: {str(e)}'}), 500

@app.route('/api/leads/<int:lead_id>', methods=['PUT'])
@token_required
def update_lead(current_user, lead_id):
    data = request.get_json()
    
    if not data:
        return jsonify({'message': 'No data provided'}), 400
    
    name = data.get('name')
    email = data.get('email')
    phone = data.get('phone')
    status = data.get('status')
    
    if status and status not in ['New', 'In Progress', 'Converted']:
        return jsonify({'message': 'Invalid status'}), 400
    
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('SELECT * FROM leads WHERE id = ?', (lead_id,))
    lead = cursor.fetchone()
    
    if not lead:
        return jsonify({'message': 'Lead not found'}), 404
    
    try:
        cursor.execute('''
            UPDATE leads 
            SET name = ?, email = ?, phone = ?, status = ?
            WHERE id = ?
        ''', (
            name if name else lead[1],
            email if email else lead[2],
            phone if phone is not None else lead[3],
            status if status else lead[4],
            lead_id
        ))
        db.commit()
        
        return jsonify({'message': 'Lead updated successfully'}), 200
    except Exception as e:
        db.rollback()
        return jsonify({'message': f'Error updating lead: {str(e)}'}), 500

@app.route('/api/leads/<int:lead_id>', methods=['DELETE'])
@token_required
def delete_lead(current_user, lead_id):
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('SELECT * FROM leads WHERE id = ?', (lead_id,))
    lead = cursor.fetchone()
    
    if not lead:
        return jsonify({'message': 'Lead not found'}), 404
    
    try:
        cursor.execute('DELETE FROM leads WHERE id = ?', (lead_id,))
        db.commit()
        
        return jsonify({'message': 'Lead deleted successfully'}), 200
    except Exception as e:
        db.rollback()
        return jsonify({'message': f'Error deleting lead: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
