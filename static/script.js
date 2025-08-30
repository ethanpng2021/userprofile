document.addEventListener('DOMContentLoaded', function() {
    loadCourses();
    loadTrainers();
    loadSessions();
    loadHolidays();
    
    // Set default dates
    const today = new Date();
    const nextMonth = new Date(today.getFullYear(), today.getMonth() + 1, today.getDate());
    
    document.getElementById('startDate').value = today.toISOString().split('T')[0];
    document.getElementById('endDate').value = nextMonth.toISOString().split('T')[0];
    
    // Form submissions
    document.getElementById('courseForm').addEventListener('submit', addCourse);
    document.getElementById('trainerForm').addEventListener('submit', addTrainer);
    document.getElementById('scheduleForm').addEventListener('submit', createSchedule);
});

async function addCourse(e) {
    e.preventDefault();
    
    const courseData = {
        name: document.getElementById('courseName').value,
        duration_hours: parseInt(document.getElementById('durationHours').value),
        max_students: parseInt(document.getElementById('maxStudents').value),
        description: document.getElementById('courseDescription').value
    };
    
    try {
        const response = await fetch('/api/courses', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(courseData)
        });
        
        const result = await response.json();
        if (result.success) {
            alert('Course added successfully!');
            document.getElementById('courseForm').reset();
            loadCourses();
        } else {
            alert('Error adding course');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error adding course');
    }
}

async function addTrainer(e) {
    e.preventDefault();
    
    const trainerData = {
        name: document.getElementById('trainerName').value,
        email: document.getElementById('trainerEmail').value,
        specialization: document.getElementById('specialization').value
    };
    
    try {
        const response = await fetch('/api/trainers', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(trainerData)
        });
        
        const result = await response.json();
        if (result.success) {
            alert('Trainer added successfully!');
            document.getElementById('trainerForm').reset();
            loadTrainers();
        } else {
            alert('Error adding trainer');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error adding trainer');
    }
}

async function createSchedule(e) {
    e.preventDefault();
    
    const selectedDays = Array.from(document.querySelectorAll('.weekdays input:checked'))
        .map(cb => parseInt(cb.value));
    
    if (selectedDays.length === 0) {
        alert('Please select at least one weekday');
        return;
    }
    
    const scheduleData = {
        name: document.getElementById('scheduleName').value,
        start_date: document.getElementById('startDate').value,
        end_date: document.getElementById('endDate').value,
        classes_per_course: parseInt(document.getElementById('classesPerCourse').value),
        classes_per_week: parseInt(document.getElementById('classesPerWeek').value),
        classes_per_month: parseInt(document.getElementById('classesPerMonth').value),
        regularity_days: selectedDays,
        distribution_strategy: document.getElementById('distributionStrategy').value
    };
    
    try {
        const response = await fetch('/api/schedule', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(scheduleData)
        });
        
        const result = await response.json();
        if (result.success) {
            alert(`Schedule created successfully! ${result.message}`);
            document.getElementById('scheduleForm').reset();
            loadSessions();
        } else {
            alert(`Error creating schedule: ${result.error}`);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error creating schedule');
    }
}

async function loadCourses() {
    try {
        const response = await fetch('/api/courses');
        const courses = await response.json();
        
        const coursesList = document.getElementById('coursesList');
        coursesList.innerHTML = courses.map(course => `
            <div class="course-item">
                <h3>${course.name}</h3>
                <p><strong>Duration:</strong> ${course.duration_hours} hours</p>
                <p><strong>Max Students:</strong> ${course.max_students}</p>
                <p><strong>Description:</strong> ${course.description || 'No description'}</p>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading courses:', error);
    }
}

async function loadTrainers() {
    try {
        const response = await fetch('/api/trainers');
        const trainers = await response.json();
        
        const trainersList = document.getElementById('trainersList');
        trainersList.innerHTML = trainers.map(trainer => `
            <div class="trainer-item">
                <h3>${trainer.name}</h3>
                <p><strong>Email:</strong> ${trainer.email}</p>
                <p><strong>Specialization:</strong> ${trainer.specialization || 'Not specified'}</p>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading trainers:', error);
    }
}

async function loadSessions() {
    try {
        const response = await fetch('/api/sessions');
        const sessions = await response.json();
        
        const sessionsList = document.getElementById('sessionsList');
        if (sessions.length === 0) {
            sessionsList.innerHTML = '<p>No sessions scheduled yet.</p>';
            return;
        }
        
        sessionsList.innerHTML = sessions.map(session => `
            <div class="session-item">
                <h3>${session.course}</h3>
                <p><strong>Trainer:</strong> ${session.trainer}</p>
                <p><strong>Start:</strong> ${session.start_datetime}</p>
                <p><strong>End:</strong> ${session.end_datetime}</p>
                <p><strong>Students:</strong> ${session.current_students}/${session.max_students}</p>
                <p><strong>Status:</strong> ${session.status}</p>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading sessions:', error);
    }
}

async function loadHolidays() {
    try {
        const response = await fetch('/api/holidays');
        const holidays = await response.json();
        
        const holidaysList = document.getElementById('holidaysList');
        holidaysList.innerHTML = holidays.map(holiday => `
            <div class="holiday-item">
                <h3>${holiday.name}</h3>
                <p><strong>Date:</strong> ${holiday.date}</p>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading holidays:', error);
    }
}
