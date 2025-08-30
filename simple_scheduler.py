#!/usr/bin/env python3
"""
Simple Course Scheduler - Command Line Version
Works with standard Python libraries
"""

import sqlite3
import json
from datetime import datetime, timedelta, date

class SimpleCourseScheduler:
    def __init__(self):
        self.db_path = 'scheduler.db'
        self.singapore_holidays = self._fetch_singapore_holidays()
        self.init_database()
    
    def _fetch_singapore_holidays(self):
        """Fetch Singapore public holidays for the current year"""
        current_year = datetime.now().year
        holidays = []
        
        # Singapore public holidays (2024)
        holiday_data = {
            f"{current_year}-01-01": "New Year's Day",
            f"{current_year}-02-10": "Chinese New Year",
            f"{current_year}-02-11": "Chinese New Year",
            f"{current_year}-04-10": "Good Friday",
            f"{current_year}-05-01": "Labour Day",
            f"{current_year}-06-17": "Hari Raya Haji",
            f"{current_year}-08-09": "National Day",
            f"{current_year}-11-02": "Deepavali",
            f"{current_year}-12-25": "Christmas Day"
        }
        
        for date_str, name in holiday_data.items():
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            holidays.append({
                'date': date_obj,
                'name': name
            })
        
        return holidays
    
    def init_database(self):
        """Initialize the database with tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                duration_hours INTEGER NOT NULL,
                max_students INTEGER NOT NULL,
                description TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trainers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                specialization TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS class_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL,
                trainer_id INTEGER NOT NULL,
                start_datetime TEXT NOT NULL,
                end_datetime TEXT NOT NULL,
                max_students INTEGER NOT NULL,
                current_students INTEGER DEFAULT 0,
                status TEXT DEFAULT 'scheduled',
                FOREIGN KEY (course_id) REFERENCES courses (id),
                FOREIGN KEY (trainer_id) REFERENCES trainers (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_course(self, name, duration_hours, max_students, description=""):
        """Add a new course"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO courses (name, duration_hours, max_students, description)
            VALUES (?, ?, ?, ?)
        ''', (name, duration_hours, max_students, description))
        
        course_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        print(f"✓ Course '{name}' added with ID: {course_id}")
        return course_id
    
    def add_trainer(self, name, email, specialization=""):
        """Add a new trainer"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO trainers (name, email, specialization)
            VALUES (?, ?, ?)
        ''', (name, email, specialization))
        
        trainer_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        print(f"✓ Trainer '{name}' added with ID: {trainer_id}")
        return trainer_id
    
    def is_holiday(self, date):
        """Check if a date is a public holiday"""
        return any(holiday['date'] == date for holiday in self.singapore_holidays)
    
    def is_weekend(self, date):
        """Check if a date falls on weekend"""
        return date.weekday() >= 5
    
    def create_schedule(self, start_date, end_date, classes_per_course, 
                       classes_per_week, classes_per_month, regularity_days, 
                       distribution_strategy='fifo'):
        """Create schedule based on parameters"""
        
        # Convert dates
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Get courses and trainers
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM courses')
        courses = cursor.fetchall()
        
        cursor.execute('SELECT * FROM trainers')
        trainers = cursor.fetchall()
        
        conn.close()
        
        if not courses:
            print("❌ No courses found. Please add courses first.")
            return
        
        if not trainers:
            print("❌ No trainers found. Please add trainers first.")
            return
        
        created_sessions = []
        current_date = start_date
        
        print(f"\n📅 Creating schedule from {start_date} to {end_date}")
        print(f"📚 Classes per course: {classes_per_course}")
        print(f"📅 Classes per week: {classes_per_week}")
        print(f"📅 Classes per month: {classes_per_month}")
        print(f"📅 Regularity days: {[['Mon', 'Tue', 'Wed', 'Thu', 'Fri'][d] for d in regularity_days]}")
        print(f"👥 Distribution strategy: {distribution_strategy.upper()}")
        
        while current_date <= end_date:
            # Check if current date is valid for scheduling
            if (current_date.weekday() in regularity_days and 
                not self.is_weekend(current_date) and 
                not self.is_holiday(current_date)):
                
                # Create classes for this date
                for course in courses:
                    course_id, course_name, duration_hours, max_students, description = course
                    
                    # Check if we've reached the limit for this course
                    conn = sqlite3.connect(self.db_path)
                    cursor = conn.cursor()
                    
                    cursor.execute('''
                        SELECT COUNT(*) FROM class_sessions 
                        WHERE course_id = ? AND start_datetime >= ? AND start_datetime <= ?
                    ''', (course_id, start_date.isoformat(), end_date.isoformat()))
                    
                    existing_sessions = cursor.fetchone()[0]
                    
                    if existing_sessions >= classes_per_course:
                        conn.close()
                        continue
                    
                    # Check weekly and monthly limits
                    week_start = current_date - timedelta(days=current_date.weekday())
                    month_start = current_date.replace(day=1)
                    
                    cursor.execute('''
                        SELECT COUNT(*) FROM class_sessions 
                        WHERE start_datetime >= ? AND start_datetime < ?
                    ''', (week_start.isoformat(), (week_start + timedelta(days=7)).isoformat()))
                    
                    weekly_sessions = cursor.fetchone()[0]
                    
                    cursor.execute('''
                        SELECT COUNT(*) FROM class_sessions 
                        WHERE start_datetime >= ? AND start_datetime < ?
                    ''', (month_start.isoformat(), (month_start.replace(month=month_start.month + 1) if month_start.month < 12 else month_start.replace(year=month_start.year + 1, month=1)).isoformat()))
                    
                    monthly_sessions = cursor.fetchone()[0]
                    
                    if weekly_sessions >= classes_per_week or monthly_sessions >= classes_per_month:
                        conn.close()
                        continue
                    
                    # Assign trainer based on distribution strategy
                    trainer = self._assign_trainer(trainers, distribution_strategy, cursor)
                    if not trainer:
                        conn.close()
                        continue
                    
                    # Create class session
                    start_time = datetime.combine(current_date, datetime.min.time().replace(hour=9))  # 9 AM start
                    end_time = start_time + timedelta(hours=duration_hours)
                    
                    cursor.execute('''
                        INSERT INTO class_sessions 
                        (course_id, trainer_id, start_datetime, end_datetime, max_students)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (course_id, trainer[0], start_time.isoformat(), end_time.isoformat(), max_students))
                    
                    created_sessions.append({
                        'course': course_name,
                        'trainer': trainer[1],
                        'start_time': start_time.strftime('%Y-%m-%d %H:%M'),
                        'end_time': end_time.strftime('%Y-%m-%d %H:%M')
                    })
                    
                    conn.commit()
                    conn.close()
            
            current_date += timedelta(days=1)
        
        print(f"\n✅ Schedule created successfully!")
        print(f"📊 Total sessions created: {len(created_sessions)}")
        
        if created_sessions:
            print("\n📋 Created sessions:")
            for session in created_sessions:
                print(f"  • {session['course']} with {session['trainer']}")
                print(f"    {session['start_time']} - {session['end_time']}")
    
    def _assign_trainer(self, trainers, strategy, cursor):
        """Assign trainer based on distribution strategy"""
        if not trainers:
            return None
        
        if strategy == 'fifo':
            # First In, First Out - assign to trainer with least recent class
            trainer_loads = []
            for trainer in trainers:
                cursor.execute('''
                    SELECT MAX(start_datetime) FROM class_sessions 
                    WHERE trainer_id = ?
                ''', (trainer[0],))
                
                last_class = cursor.fetchone()[0]
                if last_class:
                    last_date = datetime.fromisoformat(last_class).date()
                else:
                    last_date = date.min
                
                trainer_loads.append((trainer, last_date))
            
            return min(trainer_loads, key=lambda x: x[1])[0]
            
        elif strategy == 'equal':
            # Equal distribution - assign to trainer with least classes
            trainer_loads = []
            for trainer in trainers:
                cursor.execute('''
                    SELECT COUNT(*) FROM class_sessions 
                    WHERE trainer_id = ?
                ''', (trainer[0],))
                
                class_count = cursor.fetchone()[0]
                trainer_loads.append((trainer, class_count))
            
            return min(trainer_loads, key=lambda x: x[1])[0]
            
        elif strategy == 'random':
            # Random distribution
            import random
            return random.choice(trainers)
        else:
            return trainers[0]
    
    def list_courses(self):
        """List all courses"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM courses')
        courses = cursor.fetchall()
        
        conn.close()
        
        if not courses:
            print("📚 No courses found.")
            return
        
        print("\n📚 Available Courses:")
        for course in courses:
            print(f"  ID: {course[0]}")
            print(f"  Name: {course[1]}")
            print(f"  Duration: {course[2]} hours")
            print(f"  Max Students: {course[3]}")
            print(f"  Description: {course[4] or 'No description'}")
            print()
    
    def list_trainers(self):
        """List all trainers"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM trainers')
        trainers = cursor.fetchall()
        
        conn.close()
        
        if not trainers:
            print("👥 No trainers found.")
            return
        
        print("\n👥 Available Trainers:")
        for trainer in trainers:
            print(f"  ID: {trainer[0]}")
            print(f"  Name: {trainer[1]}")
            print(f"  Email: {trainer[2]}")
            print(f"  Specialization: {trainer[3] or 'Not specified'}")
            print()
    
    def list_sessions(self):
        """List all scheduled sessions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT cs.*, c.name as course_name, t.name as trainer_name
            FROM class_sessions cs
            JOIN courses c ON cs.course_id = c.id
            JOIN trainers t ON cs.trainer_id = t.id
            ORDER BY cs.start_datetime
        ''')
        
        sessions = cursor.fetchall()
        
        conn.close()
        
        if not sessions:
            print("📅 No sessions scheduled yet.")
            return
        
        print("\n📅 Scheduled Sessions:")
        for session in sessions:
            print(f"  Course: {session[8]}")
            print(f"  Trainer: {session[9]}")
            print(f"  Start: {session[3]}")
            print(f"  End: {session[4]}")
            print(f"  Students: {session[6]}/{session[5]}")
            print(f"  Status: {session[7]}")
            print()
    
    def list_holidays(self):
        """List Singapore public holidays"""
        print("\n🇸🇬 Singapore Public Holidays:")
        for holiday in self.singapore_holidays:
            print(f"  {holiday['date']}: {holiday['name']}")

def main():
    """Main function to demonstrate the scheduler"""
    scheduler = SimpleCourseScheduler()
    
    print("🏗️  Construction Safety Course Scheduler")
    print("=" * 50)
    
    # Add sample courses
    print("\n📚 Adding sample courses...")
    scheduler.add_course("Basic Safety Training", 8, 20, "Fundamental safety principles for construction workers")
    scheduler.add_course("Scaffold Safety", 6, 15, "Safe scaffolding practices and regulations")
    scheduler.add_course("Electrical Safety", 4, 12, "Electrical safety in construction environments")
    
    # Add sample trainers
    print("\n👥 Adding sample trainers...")
    scheduler.add_trainer("John Smith", "john.smith@company.com", "General Safety")
    scheduler.add_trainer("Sarah Johnson", "sarah.johnson@company.com", "Electrical Safety")
    scheduler.add_trainer("Mike Chen", "mike.chen@company.com", "Scaffold Safety")
    
    # List current data
    scheduler.list_courses()
    scheduler.list_trainers()
    scheduler.list_holidays()
    
    # Create a sample schedule
    print("\n📅 Creating sample schedule...")
    scheduler.create_schedule(
        start_date='2024-09-01',
        end_date='2024-09-30',
        classes_per_course=3,
        classes_per_week=2,
        classes_per_month=8,
        regularity_days=[0, 2, 4],  # Monday, Wednesday, Friday
        distribution_strategy='equal'
    )
    
    # List created sessions
    scheduler.list_sessions()
    
    print("\n🎉 Demo completed! Check the database file 'scheduler.db' for stored data.")

if __name__ == "__main__":
    main()
