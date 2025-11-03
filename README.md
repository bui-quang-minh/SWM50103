# Smart Scheduling Demo - Web Application

A comprehensive web application demonstrating smart allotment logic for driving lesson scheduling with role-based access control.

## Features

- **Authentication System**: Secure login with JWT tokens and password hashing
- **Role-Based Access**: Three user roles (Admin, Instructor, Student)
- **Smart Allotment Logic**: AI-powered instructor and vehicle matching
- **Web Interface**: Beautiful, responsive UI for all user roles
- **Database Integration**: MS SQL Server with SQLAlchemy ORM

## Tech Stack

- **Backend**: Python, FastAPI
- **Database**: MS SQL Server
- **ORM**: SQLAlchemy with pyodbc
- **Authentication**: JWT (python-jose), bcrypt (passlib)
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Template Engine**: Jinja2

## Project Structure

```
SWM50103/
├── main.py              # FastAPI application and routes
├── database.py          # Database configuration
├── models.py            # SQLAlchemy ORM models
├── auth.py              # Authentication utilities
├── seed_data.py         # Database seeding script
├── requirements.txt     # Python dependencies
├── templates/           # HTML templates
│   ├── login.html
│   ├── student_dashboard.html
│   ├── instructor_dashboard.html
│   └── admin_dashboard.html
└── static/             # Static assets
    ├── css/
    │   └── style.css
    └── js/
        ├── student.js
        └── admin.js
```

## Setup Instructions

### 1. Prerequisites

- Python 3.9 or higher
- MS SQL Server (local or remote)
- ODBC Driver 17 for SQL Server

### 2. Database Configuration

Edit `database.py` and update the connection settings:

```python
DB_SERVER = "MSI"  # Your SQL Server name
DB_NAME = "SmartSchedulingDB"
DB_USER = "sa"
DB_PASSWORD = "123"
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Initialize Database

Run the seed script to create tables and populate demo data:

```bash
python seed_data.py
```

### 5. Run the Application

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

The application will be available at: **http://127.0.0.1:8000**

## Demo Accounts

After running the seed script, use these credentials:

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Student | `student` | `student123` |
| Instructor | `instructor` | `instructor123` |

Additional accounts: `student2`, `instructor2`, `instructor3` (same passwords)

## User Roles & Features

### Student Dashboard
- View profile and skill level
- Book driving lessons using smart allotment
- View scheduled lessons
- Automatic instructor and vehicle assignment

### Instructor Dashboard
- View assigned lessons
- See schedule overview
- View specialty and location preferences

### Admin Dashboard
- Manage all users (students, instructors, admins)
- Create new students and instructors
- View all vehicles and their status
- Monitor all sessions in the system

## Smart Allotment Logic

The system uses a rule-based AI scoring system to find the best instructor-vehicle pair:

### Hard Constraints (Must Pass)
1. **Instructor Availability**: Must be available on requested day/time
2. **No Conflicts**: Instructor must not have another session scheduled
3. **Vehicle Availability**: Vehicle status must be "Available"
4. **Location Match**: Vehicle must be at requested location
5. **No Vehicle Conflicts**: Vehicle must not be in use at that time

### Scoring Rules (AI V1)
1. **Skill Match (20 points)**: Instructor specialty matches student level
2. **Location Preference (10 points)**: Instructor prefers the location
3. **Vehicle Type Match (5 points)**: Manual transmission for beginners

**Maximum Score**: 35 points

## API Endpoints

### Authentication
- `POST /api/auth/login` - User login

### Admin (Auth Required)
- `POST /api/admin/users` - Create new user
- `POST /api/admin/students` - Create new student
- `POST /api/admin/instructors` - Create new instructor

### Allotment
- `GET /api/allotment/find-pair` - Find best instructor-vehicle match
- `POST /api/sessions/book` - Book a new session

### Web Routes
- `GET /` - Home (redirects to login)
- `GET /login` - Login page
- `POST /login` - Login form submission
- `GET /logout` - Logout
- `GET /student/dashboard` - Student dashboard
- `GET /instructor/dashboard` - Instructor dashboard
- `GET /admin/dashboard` - Admin dashboard

## Database Schema

### Tables
- **Users**: User accounts with authentication
- **Students**: Student profiles and skill levels
- **Instructors**: Instructor profiles and specialties
- **InstructorAvailability**: Instructor schedule availability
- **Vehicles**: Vehicle inventory and locations
- **Sessions**: Scheduled driving lessons

## Development

### Adding New Features

1. **New Models**: Add to `models.py`
2. **New Routes**: Add to `main.py`
3. **Authentication Logic**: Modify `auth.py`
4. **Templates**: Add HTML to `templates/`
5. **Styling**: Update `static/css/style.css`
6. **Client Logic**: Add JS to `static/js/`

### Database Migrations

For production, use Alembic for database migrations:

```bash
pip install alembic
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

## Security Notes

- Change `SECRET_KEY` in `auth.py` for production
- Use environment variables for database credentials
- Enable HTTPS in production
- Implement rate limiting for API endpoints
- Add CORS configuration if needed

## Troubleshooting

### Database Connection Issues
- Verify SQL Server is running
- Check ODBC Driver 17 is installed
- Confirm database credentials
- Ensure firewall allows connections

### Import Errors
- Run `pip install -r requirements.txt`
- Check Python version (3.9+)

### Template Not Found
- Ensure `templates/` directory exists
- Check file names match routes

## License

This is a demo project for educational purposes.

## Support

For issues or questions, please check the code comments or review the API documentation at:
http://127.0.0.1:8000/docs (when running)
