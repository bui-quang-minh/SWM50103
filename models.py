"""
SQLAlchemy ORM models for Smart Scheduling Demo.
Defines the database schema tables for MS SQL Server.
"""

from sqlalchemy import Column, Integer, String, Time, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    """
    Users table - stores user accounts with authentication and role information.
    """
    __tablename__ = "Users"

    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False, unique=True)
    email = Column(String(100), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # 'student', 'instructor', 'admin'
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, nullable=True)

    # Relationships
    student_profile = relationship("Student", back_populates="user", uselist=False)
    instructor_profile = relationship("Instructor", back_populates="user", uselist=False)

    def __repr__(self):
        return f"<User(id={self.user_id}, username={self.username}, role={self.role})>"


class Student(Base):
    """
    Students table - stores student-specific information.
    """
    __tablename__ = "Students"

    student_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("Users.user_id"), nullable=False, unique=True)
    skill_level = Column(String(50), nullable=False)  # e.g., 'CoBan', 'SaHinh'
    preferred_location = Column(String(100), nullable=True)

    # Relationships
    user = relationship("User", back_populates="student_profile")
    sessions = relationship("Session", back_populates="student")

    def __repr__(self):
        return f"<Student(id={self.student_id}, user_id={self.user_id}, level={self.skill_level})>"


class Instructor(Base):
    """
    Instructors table - stores instructor information and preferences.
    """
    __tablename__ = "Instructors"

    instructor_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("Users.user_id"), nullable=False, unique=True)
    specialty = Column(String(50), nullable=False)  # e.g., 'CoBan', 'SaHinh'
    location_preference = Column(String(100), nullable=True)  # e.g., 'SanTapCauGiay'

    # Relationships
    user = relationship("User", back_populates="instructor_profile")
    availability = relationship("InstructorAvailability", back_populates="instructor")
    sessions = relationship("Session", back_populates="instructor")

    def __repr__(self):
        return f"<Instructor(id={self.instructor_id}, specialty={self.specialty})>"


class InstructorAvailability(Base):
    """
    InstructorAvailability table - stores when instructors are available.
    """
    __tablename__ = "InstructorAvailability"

    availability_id = Column(Integer, primary_key=True, index=True)
    instructor_id = Column(Integer, ForeignKey("Instructors.instructor_id"), nullable=False)
    day_of_week = Column(Integer, nullable=False)  # 0=Sunday, 1=Monday, ..., 6=Saturday
    start_time = Column(Time, nullable=False)  # e.g., '08:00:00'
    end_time = Column(Time, nullable=False)  # e.g., '17:00:00'

    # Relationships
    instructor = relationship("Instructor", back_populates="availability")

    def __repr__(self):
        return f"<InstructorAvailability(instructor_id={self.instructor_id}, day={self.day_of_week})>"


class Vehicle(Base):
    """
    Vehicles table - stores vehicle information and status.
    """
    __tablename__ = "Vehicles"

    vehicle_id = Column(Integer, primary_key=True, index=True)
    license_plate = Column(String(15), nullable=False, unique=True)
    type = Column(String(10), nullable=False)  # e.g., 'SoSan', 'TuDong'
    location = Column(String(100), nullable=False)  # e.g., 'SanTapCauGiay'
    status = Column(String(15), nullable=False)  # e.g., 'Available', 'Maintenance'

    # Relationships
    sessions = relationship("Session", back_populates="vehicle")

    def __repr__(self):
        return f"<Vehicle(id={self.vehicle_id}, plate={self.license_plate}, type={self.type})>"


class Session(Base):
    """
    Sessions table - stores scheduled driving sessions.
    Used to check for scheduling conflicts.
    """
    __tablename__ = "Sessions"

    session_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("Students.student_id"), nullable=True)
    instructor_id = Column(Integer, ForeignKey("Instructors.instructor_id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("Vehicles.vehicle_id"), nullable=False)
    start_time = Column(DateTime(timezone=True), nullable=False)  # Timezone-aware datetime
    duration_minutes = Column(Integer, default=60, nullable=False)  # Lesson duration
    location = Column(String(100), nullable=False)
    status = Column(String(15), nullable=False)  # e.g., 'Scheduled', 'Cancelled', 'Completed'

    # Relationships
    student = relationship("Student", back_populates="sessions")
    instructor = relationship("Instructor", back_populates="sessions")
    vehicle = relationship("Vehicle", back_populates="sessions")

    def __repr__(self):
        return f"<Session(id={self.session_id}, instructor={self.instructor_id}, vehicle={self.vehicle_id})>"
