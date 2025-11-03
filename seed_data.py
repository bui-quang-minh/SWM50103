"""
Database seeding script for Smart Scheduling Demo.
Creates demo users, instructors, students, vehicles, and availability data.
"""

from datetime import datetime, time, timedelta
from database import SessionLocal, engine, Base
from models import User, Student, Instructor, InstructorAvailability, Vehicle
from auth import get_password_hash

def seed_database():
    """Populate database with demo data"""
    db = SessionLocal()

    try:
        print("Starting database seeding...")

        # Create tables if they don't exist
        Base.metadata.create_all(bind=engine)
        print("✓ Tables created")

        # Check if data already exists
        existing_users = db.query(User).count()
        if existing_users > 0:
            print(f"! Database already contains {existing_users} users. Skipping seed.")
            return

        # ====================================================================
        # 1. Create Admin User
        # ====================================================================
        admin_user = User(
            username="admin",
            email="admin@example.com",
            password_hash=get_password_hash("admin123"),
            full_name="Admin User",
            role="admin",
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(admin_user)
        db.flush()
        print("✓ Admin user created")

        # ====================================================================
        # 2. Create Student Users and Profiles
        # ====================================================================
        # Student 1 - Beginner
        student1_user = User(
            username="student",
            email="student@example.com",
            password_hash=get_password_hash("student123"),
            full_name="Nguyen Van An",
            role="student",
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(student1_user)
        db.flush()

        student1 = Student(
            user_id=student1_user.user_id,
            skill_level="Co Ban",
            preferred_location="San Tap Cau Giay"
        )
        db.add(student1)

        # Student 2 - Advanced
        student2_user = User(
            username="student2",
            email="student2@example.com",
            password_hash=get_password_hash("student123"),
            full_name="Tran Thi Bich",
            role="student",
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(student2_user)
        db.flush()

        student2 = Student(
            user_id=student2_user.user_id,
            skill_level="Sa Hinh",
            preferred_location="San Tap Ha Dong"
        )
        db.add(student2)

        # Student 3 - Intermediate
        student3_user = User(
            username="student3",
            email="student3@example.com",
            password_hash=get_password_hash("student123"),
            full_name="Le Van Cuong",
            role="student",
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(student3_user)
        db.flush()

        student3 = Student(
            user_id=student3_user.user_id,
            skill_level="Co Ban",
            preferred_location="San Tap Thanh Xuan"
        )
        db.add(student3)

        print("✓ Student users created")

        # ====================================================================
        # 3. Create Instructor Users and Profiles
        # ====================================================================
        # Instructor 1 - Basic Specialist
        instructor1_user = User(
            username="instructor",
            email="instructor@example.com",
            password_hash=get_password_hash("instructor123"),
            full_name="Le Van Chien",
            role="instructor",
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(instructor1_user)
        db.flush()

        instructor1 = Instructor(
            user_id=instructor1_user.user_id,
            specialty="Co Ban",
            location_preference="San Tap Cau Giay"
        )
        db.add(instructor1)
        db.flush()

        # Instructor 2 - Advanced Specialist
        instructor2_user = User(
            username="instructor2",
            email="instructor2@example.com",
            password_hash=get_password_hash("instructor123"),
            full_name="Pham Thi Dung",
            role="instructor",
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(instructor2_user)
        db.flush()

        instructor2 = Instructor(
            user_id=instructor2_user.user_id,
            specialty="Sa Hinh",
            location_preference="San Tap Ha Dong"
        )
        db.add(instructor2)
        db.flush()

        # Instructor 3 - Basic Specialist at different location
        instructor3_user = User(
            username="instructor3",
            email="instructor3@example.com",
            password_hash=get_password_hash("instructor123"),
            full_name="Hoang Van Tuan",
            role="instructor",
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(instructor3_user)
        db.flush()

        instructor3 = Instructor(
            user_id=instructor3_user.user_id,
            specialty="Co Ban",
            location_preference="San Tap Thanh Xuan"
        )
        db.add(instructor3)
        db.flush()

        # Instructor 4 - Multi-specialist
        instructor4_user = User(
            username="instructor4",
            email="instructor4@example.com",
            password_hash=get_password_hash("instructor123"),
            full_name="Nguyen Thi Hong",
            role="instructor",
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(instructor4_user)
        db.flush()

        instructor4 = Instructor(
            user_id=instructor4_user.user_id,
            specialty="Sa Hinh",
            location_preference="San Tap Cau Giay"
        )
        db.add(instructor4)
        db.flush()

        print("✓ Instructor users created")

        # ====================================================================
        # 4. Create Instructor Availability Schedules (Next 5 Months)
        # ====================================================================

        # Get today's date
        today = datetime.now().date()

        # Calculate 5 months from now
        end_date = today + timedelta(days=150)  # Approximately 5 months

        print("✓ Creating availability schedules for next 5 months...")

        # Instructor 1: Monday-Friday, 8:00-17:00 (Full-time)
        for day in range(1, 6):  # Monday to Friday
            availability = InstructorAvailability(
                instructor_id=instructor1.instructor_id,
                day_of_week=day,
                start_time=time(8, 0, 0),
                end_time=time(17, 0, 0)
            )
            db.add(availability)

        # Instructor 2: Monday-Saturday, 9:00-18:00 (Extended hours)
        for day in range(1, 7):  # Monday to Saturday
            availability = InstructorAvailability(
                instructor_id=instructor2.instructor_id,
                day_of_week=day,
                start_time=time(9, 0, 0),
                end_time=time(18, 0, 0)
            )
            db.add(availability)

        # Instructor 3: Tuesday-Saturday, 8:00-16:00 (Part-time schedule)
        for day in range(2, 7):  # Tuesday to Saturday
            availability = InstructorAvailability(
                instructor_id=instructor3.instructor_id,
                day_of_week=day,
                start_time=time(8, 0, 0),
                end_time=time(16, 0, 0)
            )
            db.add(availability)

        # Instructor 4: Monday-Sunday, 10:00-19:00 (Weekend included)
        for day in range(0, 7):  # All days including Sunday
            availability = InstructorAvailability(
                instructor_id=instructor4.instructor_id,
                day_of_week=day,
                start_time=time(10, 0, 0),
                end_time=time(19, 0, 0)
            )
            db.add(availability)

        print("✓ Instructor availability schedules created")

        # ====================================================================
        # 5. Create Vehicles
        # ====================================================================
        vehicles_data = [
            # Cau Giay location
            {"license_plate": "30A-12345", "type": "So San", "location": "San Tap Cau Giay", "status": "Available"},
            {"license_plate": "30A-67890", "type": "Tu Dong", "location": "San Tap Cau Giay", "status": "Available"},
            {"license_plate": "30A-11111", "type": "So San", "location": "San Tap Cau Giay", "status": "Available"},
            {"license_plate": "30B-22456", "type": "Tu Dong", "location": "San Tap Cau Giay", "status": "Available"},

            # Ha Dong location
            {"license_plate": "29B-33222", "type": "So San", "location": "San Tap Ha Dong", "status": "Available"},
            {"license_plate": "29B-44333", "type": "Tu Dong", "location": "San Tap Ha Dong", "status": "Available"},
            {"license_plate": "29B-55444", "type": "So San", "location": "San Tap Ha Dong", "status": "Maintenance"},
            {"license_plate": "29C-66555", "type": "So San", "location": "San Tap Ha Dong", "status": "Available"},

            # Thanh Xuan location
            {"license_plate": "30C-77555", "type": "So San", "location": "San Tap Thanh Xuan", "status": "Available"},
            {"license_plate": "30C-88666", "type": "Tu Dong", "location": "San Tap Thanh Xuan", "status": "Available"},
            {"license_plate": "30D-99777", "type": "So San", "location": "San Tap Thanh Xuan", "status": "Available"},
            {"license_plate": "30D-10888", "type": "Tu Dong", "location": "San Tap Thanh Xuan", "status": "Available"},
        ]

        for vehicle_data in vehicles_data:
            vehicle = Vehicle(**vehicle_data)
            db.add(vehicle)

        print("✓ Vehicles created")

        # Commit all changes
        db.commit()
        print("\n✅ Database seeding completed successfully!")
        print("\n📋 Demo Login Credentials:")
        print("   Admin:      username='admin'      password='admin123'")
        print("   Student:    username='student'    password='student123'")
        print("   Instructor: username='instructor' password='instructor123'")
        print("\n   Additional accounts:")
        print("   - student2, student3 (password: student123)")
        print("   - instructor2, instructor3, instructor4 (password: instructor123)")
        print("\n📅 Instructor Availability:")
        print(f"   - Schedules created for next 5 months (until ~{end_date.strftime('%Y-%m-%d')})")
        print("   - 4 instructors with varying schedules")
        print("   - 12 vehicles across 3 locations")

    except Exception as e:
        print(f"\n❌ Error during seeding: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
