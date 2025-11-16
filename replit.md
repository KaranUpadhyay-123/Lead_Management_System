# Lead Management System

## Overview
A professional full-stack lead management system with JWT authentication, CRUD operations, and an elegant Tailwind CSS interface. Built as an internship assignment demonstrating modern web development practices.

## Technology Stack
- **Backend**: Python Flask with JWT authentication
- **Database**: SQLite for persistent storage
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Styling**: Tailwind CSS
- **Authentication**: JWT tokens with Bearer authentication

## Project Structure
```
/
├── backend/
│   ├── app.py          # Flask API endpoints and JWT middleware
│   └── database.py     # SQLite database initialization and helpers
├── frontend/
│   ├── index.html      # Login page
│   ├── login.js        # Login functionality
│   ├── leads.html      # Leads dashboard
│   └── leads.js        # Leads CRUD operations
├── server.py           # Main server combining frontend and backend
├── requirements.txt    # Python dependencies
└── leads.db           # SQLite database (auto-generated)
```

## Features Implemented
- ✅ JWT-based authentication with login page
- ✅ Protected API endpoints with token verification
- ✅ Lead CRUD operations (Create, Read, Update, Delete)
- ✅ Pagination with customizable page size
- ✅ Search functionality across name, email, and phone
- ✅ Professional UI with Tailwind CSS
- ✅ Responsive design for mobile and desktop
- ✅ Status management (New, In Progress, Converted)
- ✅ SQLite database for persistent storage
- ✅ Form validation and error handling
- ✅ Delete confirmation prompts

## Demo Credentials
- **Email**: admin@example.com
- **Password**: admin123

## API Endpoints
- `POST /api/auth/login` - User authentication
- `GET /api/leads` - Fetch all leads (with pagination and search)
- `POST /api/leads` - Create new lead
- `PUT /api/leads/:id` - Update existing lead
- `DELETE /api/leads/:id` - Delete lead

## Database Schema
### Leads Table
- `id` (INTEGER, PRIMARY KEY)
- `name` (TEXT, NOT NULL)
- `email` (TEXT, NOT NULL)
- `phone` (TEXT)
- `status` (TEXT, DEFAULT 'New')
- `created_at` (TIMESTAMP)

## Recent Changes
- 2025-11-16: Initial project setup with complete CRUD functionality
- 2025-11-16: Added JWT authentication and protected routes
- 2025-11-16: Implemented pagination and search features
- 2025-11-16: Styled with Tailwind CSS for professional appearance

## Development Notes
- The application uses SQLite for data persistence
- JWT tokens expire after 24 hours
- The database is initialized with 10 sample leads on first run
- All API routes except login require Bearer token authentication
- Frontend uses localStorage for token management
