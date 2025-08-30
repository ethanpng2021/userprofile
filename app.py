from flask import Flask, request, jsonify, render_template
from models import db
from scheduler import CourseScheduler
import json
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///scheduler.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Initialize scheduler
scheduler = CourseScheduler()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/courses', methods=['GET', 'POST'])
def courses():
    if request.method == 'POST':
        data = request.json
        from models import Course
        course = Course(
            name=data['name'],
            duration_hours=data['duration_hours'],
            max_students=data['max_students'],
            description=data.get('description', '')
        )
        db.session.add(course)
        db.session.commit()
        return jsonify({"success": True, "id": course.id})
    
    from models import Course
    courses = Course.query.all()
    return jsonify([{
        'id': c.id,
        'name': c.name,
        'duration_hours': c.duration_hours,
        'max_students': c.max_students,
        'description': c.description
    } for c in courses])

@app.route('/api/trainers', methods=['GET', 'POST'])
def trainers():
    if request.method == 'POST':
        data = request.json
        from models import Trainer
        trainer = Trainer(
            name=data['name'],
            email=data['email'],
            specialization=data.get('specialization', '')
        )
        db.session.add(trainer)
        db.session.commit()
        return jsonify({"success": True, "id": trainer.id})
    
    from models import Trainer
    trainers = Trainer.query.all()
    return jsonify([{
        'id': t.id,
        'name': t.name,
        'email': t.email,
        'specialization': t.specialization
    } for t in trainers])

@app.route('/api/schedule', methods=['POST'])
def create_schedule():
    data = request.json
    
    from models import SchedulerConfig
    # Create scheduler configuration
    config = SchedulerConfig(
        name=data['name'],
        start_date=datetime.strptime(data['start_date'], '%Y-%m-%d').date(),
        end_date=datetime.strptime(data['end_date'], '%Y-%m-%d').date(),
        classes_per_course=data['classes_per_course'],
        classes_per_week=data['classes_per_week'],
        classes_per_month=data['classes_per_month'],
        regularity_days=json.dumps(data['regularity_days']),
        distribution_strategy=data['distribution_strategy']
    )
    
    db.session.add(config)
    db.session.commit()
    
    # Create the actual schedule
    result = scheduler.create_schedule(config.id)
    return jsonify(result)

@app.route('/api/sessions')
def get_sessions():
    from models import ClassSession, Course, Trainer
    sessions = ClassSession.query.all()
    return jsonify([{
        'id': s.id,
        'course': Course.query.get(s.course_id).name,
        'trainer': Trainer.query.get(s.trainer_id).name,
        'start_datetime': s.start_datetime.strftime('%Y-%m-%d %H:%M'),
        'end_datetime': s.end_datetime.strftime('%Y-%m-%d %H:%M'),
        'max_students': s.max_students,
        'current_students': s.current_students,
        'status': s.status
    } for s in sessions])

@app.route('/api/holidays')
def get_holidays():
    return jsonify(scheduler.singapore_holidays)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
