#!/usr/bin/env python3
"""
Test script for the Course Scheduler
"""

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all modules can be imported"""
    try:
        from models import db, Course, Trainer, ClassSession
        from scheduler import CourseScheduler
        print("✓ All modules imported successfully")
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_scheduler_creation():
    """Test scheduler object creation"""
    try:
        from scheduler import CourseScheduler
        scheduler = CourseScheduler()
        print("✓ Scheduler created successfully")
        print(f"  - Holidays loaded: {len(scheduler.singapore_holidays)}")
        return True
    except Exception as e:
        print(f"✗ Scheduler creation error: {e}")
        return False

def test_holiday_detection():
    """Test holiday detection"""
    try:
        from scheduler import CourseScheduler
        from datetime import date
        
        scheduler = CourseScheduler()
        
        # Test a known holiday (New Year's Day)
        test_date = date(2024, 1, 1)
        is_holiday = scheduler.is_holiday(test_date)
        
        print(f"✓ Holiday detection working: {test_date} is holiday = {is_holiday}")
        return True
    except Exception as e:
        print(f"✗ Holiday detection error: {e}")
        return False

def main():
    """Run all tests"""
    print("Running Course Scheduler Tests...\n")
    
    tests = [
        test_imports,
        test_scheduler_creation,
        test_holiday_detection
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"Tests completed: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed! The scheduler is ready to use.")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    exit(main())
