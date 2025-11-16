import sqlite3
import os
from datetime import datetime

DATABASE = 'leads.db'

def get_db():
    db = sqlite3.connect(DATABASE)
    return db

def init_db():
    if os.path.exists(DATABASE):
        return
    
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            status TEXT DEFAULT 'New',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    sample_leads = [
        ('John Doe', 'john.doe@example.com', '+1-555-0101', 'New'),
        ('Jane Smith', 'jane.smith@example.com', '+1-555-0102', 'In Progress'),
        ('Bob Johnson', 'bob.j@example.com', '+1-555-0103', 'Converted'),
        ('Alice Williams', 'alice.w@example.com', '+1-555-0104', 'New'),
        ('Charlie Brown', 'charlie.b@example.com', '+1-555-0105', 'In Progress'),
        ('Diana Prince', 'diana.p@example.com', '+1-555-0106', 'New'),
        ('Edward Norton', 'edward.n@example.com', '+1-555-0107', 'Converted'),
        ('Fiona Apple', 'fiona.a@example.com', '+1-555-0108', 'New'),
        ('George Martin', 'george.m@example.com', '+1-555-0109', 'In Progress'),
        ('Helen Mirren', 'helen.m@example.com', '+1-555-0110', 'New'),
    ]
    
    cursor.executemany('''
        INSERT INTO leads (name, email, phone, status)
        VALUES (?, ?, ?, ?)
    ''', sample_leads)
    
    db.commit()
    db.close()
    
    print('Database initialized with sample data')
