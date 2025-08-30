# Construction Safety Course Scheduler

A comprehensive Flask-based scheduling system for construction worker safety courses. This application intelligently creates class sessions while considering trainer availability, public holidays, and various distribution strategies.

## Features

### Core Functionality
- **Smart Scheduling**: Automatically creates class sessions based on configurable parameters
- **Trainer Management**: Handle trainer availability and leave management
- **Course Management**: Define courses with duration and capacity
- **Holiday Awareness**: Automatically considers Singapore public holidays
- **Weekend Avoidance**: Classes are not scheduled on weekends

### Scheduling Strategies
- **FIFO Distribution**: First In, First Out - assigns trainers based on least recent class
- **Equal Distribution**: Balances workload across all trainers
- **Random Distribution**: Randomly assigns trainers to classes

### Configuration Options
- **Time Period**: Specify start and end dates for scheduling
- **Class Limits**: Set maximum classes per course, week, and month
- **Regularity**: Choose specific weekdays (Monday, Tuesday, etc.)
- **Distribution**: Select how trainers are assigned to classes

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   python app.py
   ```

3. **Access the Application**:
   Open your browser and go to `http://localhost:5000`

## Usage

### 1. Add Courses
- Navigate to the "Add Course" section
- Enter course name, duration (in hours), and maximum students
- Optionally add a description

### 2. Add Trainers
- Go to the "Add Trainer" section
- Enter trainer name, email, and specialization
- Trainers will be automatically assigned to classes based on the selected distribution strategy

### 3. Create Schedule
- Set the scheduling period (start and end dates)
- Define class limits:
  - Classes per course
  - Classes per week
  - Classes per month
- Select weekdays for regular classes
- Choose distribution strategy
- Click "Create Schedule" to generate classes

### 4. View Results
- **Courses**: See all available courses
- **Trainers**: View trainer information
- **Scheduled Sessions**: Check generated class schedules
- **Holidays**: View Singapore public holidays

## Database Models

### Course
- Basic course information (name, duration, capacity)
- Used to determine class length and student limits

### Trainer
- Trainer details and specialization
- Automatically assigned to classes

### ClassSession
- Generated class schedules
- Links courses with trainers and time slots
- Tracks student enrollment

### SchedulerConfig
- Stores scheduling configuration
- Used to generate and regenerate schedules

### TrainerLeave
- Manages trainer availability
- Prevents scheduling conflicts

### PublicHoliday
- Singapore public holidays
- Automatically considered during scheduling

## API Endpoints

- `GET/POST /api/courses` - Manage courses
- `GET/POST /api/trainers` - Manage trainers
- `POST /api/schedule` - Create schedules
- `GET /api/sessions` - View scheduled sessions
- `GET /api/holidays` - View public holidays

## Technical Details

- **Backend**: Flask with SQLAlchemy ORM
- **Database**: SQLite (easily configurable for other databases)
- **Timezone**: Asia/Singapore
- **Scheduling Algorithm**: Intelligent date-based scheduling with conflict resolution
- **Frontend**: Modern HTML5 with CSS3 and vanilla JavaScript

## Customization

### Adding New Distribution Strategies
Extend the `_assign_trainer` method in `CourseScheduler` class to add new assignment logic.

### Modifying Holiday Data
Update the `_fetch_singapore_holidays` method to include additional holidays or fetch from external APIs.

### Database Changes
Modify the models in `models.py` and run database migrations as needed.

## Troubleshooting

### Common Issues
1. **No classes generated**: Check if courses and trainers exist
2. **Scheduling conflicts**: Verify trainer availability and leave dates
3. **Date validation**: Ensure start date is before end date

### Debug Mode
The application runs in debug mode by default. Check the console for detailed error messages.

## Future Enhancements

- **External API Integration**: Fetch holidays from government APIs
- **Advanced Scheduling**: Support for recurring schedules and exceptions
- **Notification System**: Email/SMS reminders for upcoming classes
- **Reporting**: Analytics and scheduling reports
- **User Authentication**: Multi-user support with role-based access

## License

This project is open source and available under the MIT License.
