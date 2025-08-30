# Course Scheduler Usage Guide

## Quick Start

### 1. Run the Simple Scheduler (Command Line)
```bash
python3 simple_scheduler.py
```

This will:
- Create sample courses and trainers
- Generate a sample schedule for September 2024
- Store everything in `scheduler.db`

### 2. Run the Web Interface (if Flask is available)
```bash
python3 app.py
```
Then open http://localhost:5000 in your browser.

## Command Line Interface

### Basic Operations

#### Add a Course
```python
from simple_scheduler import SimpleCourseScheduler

scheduler = SimpleCourseScheduler()
scheduler.add_course(
    name="Advanced Safety Training",
    duration_hours=12,
    max_students=25,
    description="Advanced safety protocols for supervisors"
)
```

#### Add a Trainer
```python
scheduler.add_trainer(
    name="Jane Doe",
    email="jane.doe@company.com",
    specialization="Advanced Safety"
)
```

#### Create a Schedule
```python
scheduler.create_schedule(
    start_date='2024-10-01',
    end_date='2024-10-31',
    classes_per_course=4,
    classes_per_week=3,
    classes_per_month=12,
    regularity_days=[0, 1, 3],  # Monday, Tuesday, Thursday
    distribution_strategy='equal'  # or 'fifo', 'random'
)
```

### Distribution Strategies

1. **FIFO (First In, First Out)**
   - Assigns trainers based on who had the least recent class
   - Good for ensuring all trainers get regular work

2. **Equal Distribution**
   - Balances workload across all trainers
   - Ensures fair distribution of classes

3. **Random Distribution**
   - Randomly assigns trainers to classes
   - Useful for testing or when trainer preference doesn't matter

### Regularity Days
- 0 = Monday
- 1 = Tuesday
- 2 = Wednesday
- 3 = Thursday
- 4 = Friday

### View Data
```python
scheduler.list_courses()      # Show all courses
scheduler.list_trainers()     # Show all trainers
scheduler.list_sessions()     # Show scheduled sessions
scheduler.list_holidays()     # Show Singapore holidays
```

## Web Interface Features

### Course Management
- Add new courses with duration and capacity
- View all available courses
- Edit course details

### Trainer Management
- Add trainers with contact information
- Specify specializations
- Manage trainer availability

### Schedule Creation
- Set date ranges for scheduling
- Configure class limits (per course, week, month)
- Select weekdays for regular classes
- Choose distribution strategy
- Generate schedules automatically

### Session Viewing
- View all scheduled sessions
- Check trainer assignments
- Monitor student enrollment
- Track session status

## Advanced Features

### Holiday Management
The system automatically considers:
- Singapore public holidays
- Weekends (Saturday/Sunday)
- Trainer leave (when implemented)

### Conflict Resolution
- Prevents double-booking of trainers
- Respects class duration limits
- Maintains weekly/monthly class limits

### Database Storage
All data is stored in SQLite:
- `courses` table: Course information
- `trainers` table: Trainer details
- `class_sessions` table: Scheduled classes
- Automatic foreign key relationships

## Customization

### Adding New Distribution Strategies
Extend the `_assign_trainer` method in the `SimpleCourseScheduler` class:

```python
def _assign_trainer(self, trainers, strategy, cursor):
    if strategy == 'custom':
        # Your custom logic here
        return selected_trainer
    # ... existing strategies
```

### Modifying Holiday Data
Update the `_fetch_singapore_holidays` method to include additional holidays:

```python
def _fetch_singapore_holidays(self):
    # Add your custom holidays here
    custom_holidays = {
        '2024-12-31': 'Company Holiday'
    }
    # ... existing logic
```

### Database Schema Changes
Modify the `init_database` method to add new tables or columns as needed.

## Troubleshooting

### Common Issues

1. **No classes generated**
   - Check if courses and trainers exist
   - Verify date ranges are valid
   - Ensure regularity days are selected

2. **Scheduling conflicts**
   - Check trainer availability
   - Verify class duration settings
   - Review weekly/monthly limits

3. **Database errors**
   - Ensure write permissions in the directory
   - Check if database file is locked
   - Verify SQLite is available

### Debug Mode
Add debug prints to the scheduling logic:

```python
def create_schedule(self, ...):
    print(f"Processing date: {current_date}")
    print(f"Valid for scheduling: {current_date.weekday() in regularity_days}")
    # ... rest of the method
```

## Best Practices

### Course Planning
- Set realistic duration estimates
- Consider student capacity limits
- Plan for course prerequisites

### Trainer Management
- Maintain up-to-date contact information
- Track specializations accurately
- Plan for trainer leave and availability

### Schedule Optimization
- Use appropriate distribution strategies
- Balance workload across trainers
- Consider peak training periods

### Data Maintenance
- Regularly backup the database
- Clean up old sessions
- Update holiday information annually

## Integration

### External Systems
The scheduler can be integrated with:
- HR systems for trainer data
- Learning management systems
- Calendar applications
- Notification systems

### API Endpoints
When using the web interface, all operations are available via REST API:
- `GET/POST /api/courses`
- `GET/POST /api/trainers`
- `POST /api/schedule`
- `GET /api/sessions`
- `GET /api/holidays`

## Support

For issues or questions:
1. Check the console output for error messages
2. Verify database file permissions
3. Test with simple examples first
4. Review the scheduling parameters

The system is designed to be robust and user-friendly, with comprehensive error handling and clear feedback messages.
