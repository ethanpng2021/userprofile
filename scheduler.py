from datetime import datetime, timedelta
import pytz
import json
from dateutil import relativedelta
from models import db, Course, Trainer, TrainerLeave, ClassSession, SchedulerConfig

class CourseScheduler:
    def __init__(self):
        self.singapore_holidays = self._fetch_singapore_holidays()
    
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
    
    def is_holiday(self, date):
        """Check if a date is a public holiday"""
        return any(holiday['date'] == date for holiday in self.singapore_holidays)
    
    def is_weekend(self, date):
        """Check if a date falls on weekend"""
        return date.weekday() >= 5
    
    def is_trainer_available(self, trainer_id, start_datetime, end_datetime):
        """Check if trainer is available for the given time slot"""
        # Check trainer leave
        leaves = TrainerLeave.query.filter(
            TrainerLeave.trainer_id == trainer_id,
            TrainerLeave.start_date <= start_datetime.date(),
            TrainerLeave.end_date >= end_datetime.date()
        ).first()
        
        if leaves:
            return False
        
        # Check existing classes
        existing_classes = ClassSession.query.filter(
            ClassSession.trainer_id == trainer_id,
            ClassSession.start_datetime < end_datetime,
            ClassSession.end_datetime > start_datetime
        ).first()
        
        return existing_classes is None
    
    def get_available_trainers(self, start_datetime, end_datetime):
        """Get list of available trainers for the given time slot"""
        available_trainers = []
        trainers = Trainer.query.all()
        
        for trainer in trainers:
            if self.is_trainer_available(trainer.id, start_datetime, end_datetime):
                available_trainers.append(trainer)
        
        return available_trainers
    
    def create_schedule(self, config_id):
        """Create schedule based on configuration"""
        config = SchedulerConfig.query.get(config_id)
        if not config:
            return {"error": "Configuration not found"}
        
        # Parse regularity days
        regularity_days = json.loads(config.regularity_days)
        
        # Get all courses
        courses = Course.query.all()
        if not courses:
            return {"error": "No courses found"}
        
        # Get all trainers
        trainers = Trainer.query.all()
        if not trainers:
            return {"error": "No trainers found"}
        
        created_sessions = []
        current_date = config.start_date
        
        while current_date <= config.end_date:
            # Check if current date is valid for scheduling
            if (current_date.weekday() in regularity_days and 
                not self.is_weekend(current_date) and 
                not self.is_holiday(current_date)):
                
                # Create classes for this date
                for course in courses:
                    # Check if we've reached the limit for this course
                    existing_sessions = ClassSession.query.filter(
                        ClassSession.course_id == course.id,
                        ClassSession.start_datetime >= config.start_date,
                        ClassSession.start_datetime <= config.end_date
                    ).count()
                    
                    if existing_sessions >= config.classes_per_course:
                        continue
                    
                    # Check weekly and monthly limits
                    week_start = current_date - timedelta(days=current_date.weekday())
                    month_start = current_date.replace(day=1)
                    
                    weekly_sessions = ClassSession.query.filter(
                        ClassSession.start_datetime >= week_start,
                        ClassSession.start_datetime < week_start + timedelta(days=7)
                    ).count()
                    
                    monthly_sessions = ClassSession.query.filter(
                        ClassSession.start_datetime >= month_start,
                        ClassSession.start_datetime < (month_start + relativedelta.relativedelta(months=1))
                    ).count()
                    
                    if weekly_sessions >= config.classes_per_week or monthly_sessions >= config.classes_per_month:
                        continue
                    
                    # Assign trainer based on distribution strategy
                    trainer = self._assign_trainer(trainers, config.distribution_strategy)
                    if not trainer:
                        continue
                    
                    # Create class session
                    start_time = datetime.combine(current_date, datetime.min.time().replace(hour=9))  # 9 AM start
                    start_time = pytz.timezone('Asia/Singapore').localize(start_time)
                    end_time = start_time + timedelta(hours=course.duration_hours)
                    
                    if self.is_trainer_available(trainer.id, start_time, end_time):
                        session = ClassSession(
                            course_id=course.id,
                            trainer_id=trainer.id,
                            start_datetime=start_time,
                            end_datetime=end_time,
                            max_students=course.max_students
                        )
                        db.session.add(session)
                        created_sessions.append({
                            'course': course.name,
                            'trainer': trainer.name,
                            'start_time': start_time.strftime('%Y-%m-%d %H:%M'),
                            'end_time': end_time.strftime('%Y-%m-%d %H:%M')
                        })
            
            current_date += timedelta(days=1)
        
        try:
            db.session.commit()
            return {
                "success": True,
                "message": f"Created {len(created_sessions)} class sessions",
                "sessions": created_sessions
            }
        except Exception as e:
            db.session.rollback()
            return {"error": f"Failed to create schedule: {str(e)}"}
    
    def _assign_trainer(self, trainers, strategy):
        """Assign trainer based on distribution strategy"""
        if not trainers:
            return None
        
        if strategy == 'fifo':
            # First In, First Out - assign to trainer with least recent class
            return min(trainers, key=lambda t: self._get_last_class_date(t.id))
        elif strategy == 'equal':
            # Equal distribution - assign to trainer with least classes
            return min(trainers, key=lambda t: self._get_class_count(t.id))
        elif strategy == 'random':
            # Random distribution
            import random
            return random.choice(trainers)
        else:
            return trainers[0]
    
    def _get_last_class_date(self, trainer_id):
        """Get the date of the last class for a trainer"""
        last_class = ClassSession.query.filter(
            ClassSession.trainer_id == trainer_id
        ).order_by(ClassSession.start_datetime.desc()).first()
        
        return last_class.start_datetime if last_class else datetime.min
    
    def _get_class_count(self, trainer_id):
        """Get the total number of classes for a trainer"""
        return ClassSession.query.filter(
            ClassSession.trainer_id == trainer_id
        ).count()
