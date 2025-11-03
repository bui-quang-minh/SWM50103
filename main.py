"""
Smart Scheduling Demo - FastAPI Application with Web UI
Features: Authentication, Role-based dashboards, Smart allotment logic
"""

from fastapi import FastAPI, Depends, HTTPException, Query, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime, time, timedelta
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
import pytz

from database import get_db, engine, Base
from models import User, Student, Instructor, InstructorAvailability, Vehicle, Session as SessionModel
from auth import (
    get_password_hash, authenticate_user, create_access_token,
    get_current_user, require_admin
)

# Create FastAPI application
app = FastAPI(
    title="Smart Scheduling Demo",
    description="Web application for driving lesson scheduling with role-based access",
    version="2.0.0"
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Create database tables
Base.metadata.create_all(bind=engine)


# ============================================================================
# Pydantic Models (Request/Response schemas)
# ============================================================================

class LoginRequest(BaseModel):
    username: str
    password: str


class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: str
    role: str


class StudentCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: str
    skill_level: str
    preferred_location: Optional[str] = None


class InstructorCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: str
    specialty: str
    location_preference: Optional[str] = None


class SessionRequest(BaseModel):
    start_time_iso: str
    location: str
    student_level: str


class SessionCreate(BaseModel):
    student_id: int
    start_time_iso: str
    location: str
    duration_minutes: int = 60


# ============================================================================
# Web UI Routes - Public Pages
# ============================================================================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page - redirects to login"""
    return RedirectResponse(url="/login")


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Login page"""
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login")
async def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    """Handle login form submission"""
    user = authenticate_user(db, username, password)
    if not user:
        return templates.TemplateResponse(
            "login.html",
            {"request": {}, "error": "Invalid username or password"},
            status_code=400
        )

    # Create access token
    access_token = create_access_token(
        data={"user_id": user.user_id, "username": user.username, "role": user.role}
    )

    # Redirect based on role
    if user.role == "student":
        response = RedirectResponse(url="/student/dashboard", status_code=303)
    elif user.role == "instructor":
        response = RedirectResponse(url="/instructor/dashboard", status_code=303)
    elif user.role == "admin":
        response = RedirectResponse(url="/admin/dashboard", status_code=303)
    else:
        response = RedirectResponse(url="/login", status_code=303)

    # Set token in cookie
    response.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)
    return response


@app.get("/logout")
async def logout():
    """Logout and clear session"""
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("access_token")
    return response


# ============================================================================
# Helper function to get user from cookie
# ============================================================================

async def get_user_from_cookie(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    """Get current user from cookie token"""
    token = request.cookies.get("access_token")
    if not token:
        return None

    try:
        from auth import decode_token
        token = token.replace("Bearer ", "")
        payload = decode_token(token)
        user_id = payload.get("user_id")
        user = db.query(User).filter(User.user_id == user_id).first()
        return user
    except:
        return None


async def get_current_user_from_cookie(request: Request, db: Session = Depends(get_db)) -> User:
    """Dependency to get authenticated user from cookie (raises exception if not found)"""
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )

    try:
        from auth import decode_token
        token = token.replace("Bearer ", "")
        payload = decode_token(token)
        user_id = payload.get("user_id")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )

        user = db.query(User).filter(User.user_id == user_id).first()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )

        return user
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )


# ============================================================================
# Student Dashboard Routes
# ============================================================================

@app.get("/student/dashboard", response_class=HTMLResponse)
async def student_dashboard(request: Request, db: Session = Depends(get_db)):
    """Student dashboard - book lessons and view schedule"""
    user = await get_user_from_cookie(request, db)
    if not user or user.role != "student":
        return RedirectResponse(url="/login")

    student = db.query(Student).filter(Student.user_id == user.user_id).first()
    sessions = db.query(SessionModel).filter(SessionModel.student_id == student.student_id).all()

    return templates.TemplateResponse("student_dashboard.html", {
        "request": request,
        "user": user,
        "student": student,
        "sessions": sessions
    })


# ============================================================================
# Instructor Dashboard Routes
# ============================================================================

@app.get("/instructor/dashboard", response_class=HTMLResponse)
async def instructor_dashboard(request: Request, db: Session = Depends(get_db)):
    """Instructor dashboard - view assigned lessons"""
    user = await get_user_from_cookie(request, db)
    if not user or user.role != "instructor":
        return RedirectResponse(url="/login")

    instructor = db.query(Instructor).filter(Instructor.user_id == user.user_id).first()
    sessions = db.query(SessionModel).filter(SessionModel.instructor_id == instructor.instructor_id).all()

    return templates.TemplateResponse("instructor_dashboard.html", {
        "request": request,
        "user": user,
        "instructor": instructor,
        "sessions": sessions
    })


# ============================================================================
# Admin Dashboard Routes
# ============================================================================

@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    """Admin dashboard - manage users, instructors, vehicles"""
    user = await get_user_from_cookie(request, db)
    if not user or user.role != "admin":
        return RedirectResponse(url="/login")

    users = db.query(User).all()
    instructors = db.query(Instructor).all()
    vehicles = db.query(Vehicle).all()
    sessions = db.query(SessionModel).all()

    return templates.TemplateResponse("admin_dashboard.html", {
        "request": request,
        "user": user,
        "users": users,
        "instructors": instructors,
        "vehicles": vehicles,
        "sessions": sessions
    })


# ============================================================================
# API Endpoints - Authentication
# ============================================================================

@app.post("/api/auth/login")
async def api_login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """API endpoint for login"""
    user = authenticate_user(db, login_data.username, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )

    access_token = create_access_token(
        data={"user_id": user.user_id, "username": user.username, "role": user.role}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role
        }
    }


# ============================================================================
# API Endpoints - User Management (Admin Only)
# ============================================================================

@app.post("/api/admin/users")
async def create_user(user_data: UserCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    """Create a new user (admin only)"""
    # Check if username or email already exists
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already exists")

    # Create user
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        full_name=user_data.full_name,
        role=user_data.role,
        is_active=True,
        created_at=datetime.utcnow()
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User created successfully", "user_id": new_user.user_id}


@app.post("/api/admin/students")
async def create_student(student_data: StudentCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    """Create a new student with user account"""
    # Create user first
    user = User(
        username=student_data.username,
        email=student_data.email,
        password_hash=get_password_hash(student_data.password),
        full_name=student_data.full_name,
        role="student",
        is_active=True,
        created_at=datetime.utcnow()
    )
    db.add(user)
    db.flush()

    # Create student profile
    student = Student(
        user_id=user.user_id,
        skill_level=student_data.skill_level,
        preferred_location=student_data.preferred_location
    )
    db.add(student)
    db.commit()

    return {"message": "Student created successfully", "user_id": user.user_id, "student_id": student.student_id}


@app.post("/api/admin/instructors")
async def create_instructor(instructor_data: InstructorCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    """Create a new instructor with user account"""
    # Create user first
    user = User(
        username=instructor_data.username,
        email=instructor_data.email,
        password_hash=get_password_hash(instructor_data.password),
        full_name=instructor_data.full_name,
        role="instructor",
        is_active=True,
        created_at=datetime.utcnow()
    )
    db.add(user)
    db.flush()

    # Create instructor profile
    instructor = Instructor(
        user_id=user.user_id,
        specialty=instructor_data.specialty,
        location_preference=instructor_data.location_preference
    )
    db.add(instructor)
    db.commit()

    return {"message": "Instructor created successfully", "user_id": user.user_id, "instructor_id": instructor.instructor_id}


# ============================================================================
# API Endpoints - Smart Allotment Logic
# ============================================================================

@app.get("/api/allotment/find-pair")
def find_best_pair(
    start_time_iso: str = Query(..., description="ISO 8601 datetime string (e.g., 2025-11-20T09:00:00)"),
    location: str = Query(..., description="Lesson location (e.g., SanTapCauGiay)"),
    student_level: str = Query(..., description="Student skill level (e.g., CoBan, SaHinh)"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Find the best-matched instructor and vehicle for a driving lesson request.

    Core Allotment Logic (AI V1):
    1. Parse inputs and extract day_of_week and time
    2. Filter available instructors (hard constraints)
    3. Filter available vehicles (hard constraints)
    4. Apply scoring rules to find best match
    5. Return best instructor-vehicle pair
    """

    # STEP 1: Parse Inputs
    try:
        requested_datetime = datetime.fromisoformat(start_time_iso.replace('Z', '+00:00'))
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid start_time_iso format. Expected ISO 8601 format (e.g., 2025-11-20T09:00:00)"
        )

    # Convert Python weekday (0=Mon, 6=Sun) to our schema (0=Sun, 1=Mon, 6=Sat)
    # Python: Mon=0, Tue=1, Wed=2, Thu=3, Fri=4, Sat=5, Sun=6
    # Our DB: Sun=0, Mon=1, Tue=2, Wed=3, Thu=4, Fri=5, Sat=6
    python_weekday = requested_datetime.weekday()  # 0-6, Monday=0
    day_of_week = (python_weekday + 1) % 7  # Shift: Mon=1, Tue=2, ..., Sun=0
    requested_time = requested_datetime.time()

    print(f"DEBUG: Requested datetime={requested_datetime}, day_of_week={day_of_week}, time={requested_time}, location={location}, level={student_level}")

    # STEP 2: Filter Available Instructors
    available_instructors_query = (
        db.query(Instructor)
        .join(InstructorAvailability)
        .filter(
            InstructorAvailability.day_of_week == day_of_week,
            InstructorAvailability.start_time <= requested_time,
            InstructorAvailability.end_time > requested_time
        )
    )

    available_instructor_ids = [inst.instructor_id for inst in available_instructors_query.all()]
    print(f"DEBUG: Found {len(available_instructor_ids)} instructors with availability")

    if not available_instructor_ids:
        # Debug: Check what's in the database
        all_avail = db.query(InstructorAvailability).all()
        print(f"DEBUG: Total availability records: {len(all_avail)}")
        for av in all_avail[:5]:  # Show first 5
            print(f"  - Instructor {av.instructor_id}: day={av.day_of_week}, {av.start_time}-{av.end_time}")

        raise HTTPException(
            status_code=404,
            detail=f"No available instructors found for the requested slot (day={day_of_week}, time={requested_time})."
        )

    # Exclude instructors with conflicts
    conflicting_instructor_ids = (
        db.query(SessionModel.instructor_id)
        .filter(
            SessionModel.start_time == requested_datetime,
            SessionModel.status != 'Cancelled'
        )
        .distinct()
        .all()
    )
    conflicting_instructor_ids = [row[0] for row in conflicting_instructor_ids]

    final_instructor_ids = [
        inst_id for inst_id in available_instructor_ids
        if inst_id not in conflicting_instructor_ids
    ]

    if not final_instructor_ids:
        raise HTTPException(
            status_code=404,
            detail="No available instructors found for the requested slot (all have conflicts)."
        )

    available_instructors = (
        db.query(Instructor)
        .filter(Instructor.instructor_id.in_(final_instructor_ids))
        .all()
    )

    # STEP 3: Filter Available Vehicles
    available_vehicles_query = (
        db.query(Vehicle)
        .filter(
            Vehicle.status == 'Available',
            Vehicle.location == location
        )
    )

    available_vehicle_ids = [veh.vehicle_id for veh in available_vehicles_query.all()]

    if not available_vehicle_ids:
        raise HTTPException(
            status_code=404,
            detail="No available vehicles found for the requested location."
        )

    # Exclude vehicles with conflicts
    conflicting_vehicle_ids = (
        db.query(SessionModel.vehicle_id)
        .filter(
            SessionModel.start_time == requested_datetime,
            SessionModel.status != 'Cancelled'
        )
        .distinct()
        .all()
    )
    conflicting_vehicle_ids = [row[0] for row in conflicting_vehicle_ids]

    final_vehicle_ids = [
        veh_id for veh_id in available_vehicle_ids
        if veh_id not in conflicting_vehicle_ids
    ]

    if not final_vehicle_ids:
        raise HTTPException(
            status_code=404,
            detail="No available vehicles found for the requested slot (all have conflicts)."
        )

    available_vehicles = (
        db.query(Vehicle)
        .filter(Vehicle.vehicle_id.in_(final_vehicle_ids))
        .all()
    )

    # STEP 4: Scoring Logic (Rule-Based AI)
    best_score = -1
    best_instructor = None
    best_vehicle = None

    for instructor in available_instructors:
        for vehicle in available_vehicles:
            total_score = 0

            # Rule 1: Skill Match (20 points)
            if instructor.specialty == student_level:
                total_score += 20

            # Rule 2: Location Preference (10 points)
            if instructor.location_preference == location:
                total_score += 10

            # Rule 3: Vehicle Type for Beginners (5 points)
            # Manual transmission (So San) is better for beginners (Co Ban)
            if vehicle.type == 'So San' and student_level == 'Co Ban':
                total_score += 5

            if total_score > best_score:
                best_score = total_score
                best_instructor = instructor
                best_vehicle = vehicle

    # STEP 5: Return Best Match
    if best_instructor is None or best_vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="No available instructors or vehicles found for the requested slot."
        )

    return {
        "best_match": {
            "instructor_id": best_instructor.instructor_id,
            "vehicle_id": best_vehicle.vehicle_id,
            "score": best_score
        }
    }


@app.post("/api/sessions/book")
async def book_session(
    request: Request,
    session_data: SessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_cookie)
):
    """Book a new driving lesson session using smart allotment"""
    # Get student profile
    student = db.query(Student).filter(Student.user_id == current_user.user_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")

    # Find best instructor and vehicle
    allotment_result = find_best_pair(
        start_time_iso=session_data.start_time_iso,
        location=session_data.location,
        student_level=student.skill_level,
        db=db
    )

    # Create session
    requested_datetime = datetime.fromisoformat(session_data.start_time_iso.replace('Z', '+00:00'))

    new_session = SessionModel(
        student_id=session_data.student_id,
        instructor_id=allotment_result["best_match"]["instructor_id"],
        vehicle_id=allotment_result["best_match"]["vehicle_id"],
        start_time=requested_datetime,
        duration_minutes=session_data.duration_minutes,
        location=session_data.location,
        status="Scheduled"
    )

    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return {
        "message": "Session booked successfully",
        "session_id": new_session.session_id,
        "allotment": allotment_result["best_match"]
    }


@app.delete("/api/sessions/{session_id}")
async def cancel_session(
    request: Request,
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_cookie)
):
    """Cancel a scheduled session"""
    # Get student profile
    student = db.query(Student).filter(Student.user_id == current_user.user_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")

    # Find the session
    session = db.query(SessionModel).filter(
        SessionModel.session_id == session_id,
        SessionModel.student_id == student.student_id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found or you don't have permission to cancel it")

    if session.status != "Scheduled":
        raise HTTPException(status_code=400, detail=f"Cannot cancel session with status: {session.status}")

    # Update session status to Cancelled
    session.status = "Cancelled"
    db.commit()

    return {
        "message": "Session cancelled successfully",
        "session_id": session_id
    }


# ============================================================================
# Run Application
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
