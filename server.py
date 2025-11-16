from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import app as backend_app

app = Flask(__name__, static_folder='frontend', static_url_path='')
CORS(app)

@app.route('/')
def serve_login():
    return send_from_directory('frontend', 'index.html')

@app.route('/leads.html')
def serve_leads():
    return send_from_directory('frontend', 'leads.html')

@app.route('/<path:path>')
def serve_static(path):
    if path.startswith('api/'):
        return jsonify({'error': 'API route not found'}), 404
    return send_from_directory('frontend', path)

@app.route('/api/auth/login', methods=['POST', 'OPTIONS'])
def login():
    return backend_app.view_functions['login']()

@app.route('/api/leads', methods=['GET', 'POST', 'OPTIONS'])
def leads():
    from flask import request
    if request.method == 'GET':
        return backend_app.view_functions['get_leads']()
    elif request.method == 'POST':
        return backend_app.view_functions['create_lead']()

@app.route('/api/leads/<int:lead_id>', methods=['PUT', 'DELETE', 'OPTIONS'])
def lead_detail(lead_id):
    from flask import request
    if request.method == 'PUT':
        return backend_app.view_functions['update_lead'](lead_id)
    elif request.method == 'DELETE':
        return backend_app.view_functions['delete_lead'](lead_id)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
