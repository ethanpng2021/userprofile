#!/usr/bin/env python3
"""
Demonstration of different scheduling scenarios
"""

from simple_scheduler import SimpleCourseScheduler
from datetime import datetime, timedelta

def demo_fifo_distribution():
    """Demonstrate FIFO distribution strategy"""
    print("🔄 FIFO Distribution Strategy Demo")
    print("=" * 40)
    
    scheduler = SimpleCourseScheduler()
    
    # Clear existing data and add fresh courses/trainers
    scheduler.add_course("Safety Basics", 4, 15, "Basic safety training")
    scheduler.add_course("Advanced Safety", 6, 12, "Advanced safety protocols")
    
    scheduler.add_trainer("Alice Johnson", "alice@company.com", "General Safety")
    scheduler.add_trainer("Bob Smith", "bob@company.com", "Advanced Safety")
    
    # Create schedule with FIFO strategy
    scheduler.create_schedule(
        start_date='2024-10-01',
        end_date='2024-10-15',
        classes_per_course=3,
        classes_per_week=2,
        classes_per_month=6,
        regularity_days=[0, 2, 4],  # Mon, Wed, Fri
        distribution_strategy='fifo'
    )
    
    print("\n📊 FIFO Distribution Results:")
    scheduler.list_sessions()

def demo_equal_distribution():
    """Demonstrate equal distribution strategy"""
    print("\n🔄 Equal Distribution Strategy Demo")
    print("=" * 40)
    
    scheduler = SimpleCourseScheduler()
    
    # Clear existing data and add fresh courses/trainers
    scheduler.add_course("Safety Basics", 4, 15, "Basic safety training")
    scheduler.add_course("Advanced Safety", 6, 12, "Advanced safety protocols")
    
    scheduler.add_trainer("Alice Johnson", "alice@company.com", "General Safety")
    scheduler.add_trainer("Bob Smith", "bob@company.com", "Advanced Safety")
    
    # Create schedule with equal strategy
    scheduler.create_schedule(
        start_date='2024-10-01',
        end_date='2024-10-15',
        classes_per_course=3,
        classes_per_week=2,
        classes_per_month=6,
        regularity_days=[0, 2, 4],  # Mon, Wed, Fri
        distribution_strategy='equal'
    )
    
    print("\n📊 Equal Distribution Results:")
    scheduler.list_sessions()

def demo_holiday_avoidance():
    """Demonstrate holiday avoidance"""
    print("\n🔄 Holiday Avoidance Demo")
    print("=" * 40)
    
    scheduler = SimpleCourseScheduler()
    
    # Add courses and trainers
    scheduler.add_course("Safety Training", 4, 15, "Safety training")
    scheduler.add_trainer("Trainer A", "trainer@company.com", "Safety")
    
    # Schedule around holidays (December has Christmas)
    scheduler.create_schedule(
        start_date='2024-12-20',
        end_date='2024-12-31',
        classes_per_course=2,
        classes_per_week=1,
        classes_per_month=2,
        regularity_days=[0, 1, 2, 3, 4],  # All weekdays
        distribution_strategy='fifo'
    )
    
    print("\n📊 Holiday Avoidance Results:")
    scheduler.list_sessions()
    print("\n📅 Note: Classes are not scheduled on Christmas Day (Dec 25)")

def demo_weekend_avoidance():
    """Demonstrate weekend avoidance"""
    print("\n🔄 Weekend Avoidance Demo")
    print("=" * 40)
    
    scheduler = SimpleCourseScheduler()
    
    # Add courses and trainers
    scheduler.add_course("Weekend Safety", 4, 15, "Safety training")
    scheduler.add_trainer("Weekend Trainer", "trainer@company.com", "Safety")
    
    # Try to schedule including weekends
    scheduler.create_schedule(
        start_date='2024-10-05',  # Saturday
        end_date='2024-10-12',    # Next Saturday
        classes_per_course=2,
        classes_per_week=1,
        classes_per_month=2,
        regularity_days=[0, 1, 2, 3, 4, 5, 6],  # All days including weekends
        distribution_strategy='fifo'
    )
    
    print("\n📊 Weekend Avoidance Results:")
    scheduler.list_sessions()
    print("\n📅 Note: Classes are only scheduled on weekdays despite selecting all days")

def demo_limits_enforcement():
    """Demonstrate limits enforcement"""
    print("\n🔄 Limits Enforcement Demo")
    print("=" * 40)
    
    scheduler = SimpleCourseScheduler()
    
    # Add courses and trainers
    scheduler.add_course("Limited Course", 2, 10, "Course with strict limits")
    scheduler.add_trainer("Limit Trainer", "trainer@company.com", "Training")
    
    # Try to create more classes than allowed
    scheduler.create_schedule(
        start_date='2024-11-01',
        end_date='2024-11-30',
        classes_per_course=1,      # Only 1 class per course
        classes_per_week=1,        # Only 1 class per week
        classes_per_month=2,       # Only 2 classes per month
        regularity_days=[0, 1, 2, 3, 4],  # All weekdays
        distribution_strategy='fifo'
    )
    
    print("\n📊 Limits Enforcement Results:")
    scheduler.list_sessions()
    print("\n📅 Note: Only 1 class was created due to per-course limit")

def main():
    """Run all demo scenarios"""
    print("🎯 Course Scheduler - Demo Scenarios")
    print("=" * 50)
    
    # Run different scenarios
    demo_fifo_distribution()
    demo_equal_distribution()
    demo_holiday_avoidance()
    demo_weekend_avoidance()
    demo_limits_enforcement()
    
    print("\n🎉 All demo scenarios completed!")
    print("💡 Check the database file 'scheduler.db' for all stored data")

if __name__ == "__main__":
    main()
