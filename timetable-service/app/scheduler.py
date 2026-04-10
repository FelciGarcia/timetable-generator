import random
from typing import List, Dict, Any
from datetime import datetime
import uuid
from models import TimetableConfig, ScheduledClass, Subject, Teacher, Room, Student, TimeSlot

class TimetableScheduler:
    def __init__(self):
        self.days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        self.time_slots = [
            "08:00-09:00", "09:00-10:00", "10:00-11:00", "11:00-12:00",
            "12:00-13:00", "13:00-14:00", "14:00-15:00", "15:00-16:00", "16:00-17:00"
        ]
    
    def generate_sample_data(self, config: TimetableConfig) -> Dict[str, Any]:
        """Generate sample data based on configuration"""
        subjects = []
        teachers = []
        rooms = []
        students = []
        
        # Generate subjects
        subject_names = ["Mathematics", "Physics", "Chemistry", "Biology", "Computer Science", 
                        "English", "History", "Geography", "Economics", "Psychology",
                        "Sociology", "Philosophy", "Statistics", "Data Science", "Machine Learning"]
        
        for i in range(config.subjects_count):
            subject = Subject(
                id=f"SUB{i+1:03d}",
                name=subject_names[i % len(subject_names)],
                duration_hours=random.choice([1, 2]),
                required_rooms=[f"ROOM{i%config.rooms_count+1:03d}"]
            )
            subjects.append(subject)
        
        # Generate teachers
        teacher_names = ["Dr. Smith", "Prof. Johnson", "Dr. Williams", "Prof. Brown", "Dr. Davis",
                        "Prof. Miller", "Dr. Wilson", "Prof. Moore", "Dr. Taylor", "Prof. Anderson"]
        
        for i in range(config.teachers_count):
            teacher = Teacher(
                id=f"TEA{i+1:03d}",
                name=teacher_names[i % len(teacher_names)],
                subjects=[subjects[j].id for j in range(min(3, len(subjects))) if j % config.teachers_count == i],
                max_hours_per_day=random.choice([4, 5, 6])
            )
            teachers.append(teacher)
        
        # Generate rooms
        room_types = ["Lecture Hall", "Lab", "Seminar Room", "Computer Lab"]
        for i in range(config.rooms_count):
            room = Room(
                id=f"ROOM{i+1:03d}",
                name=f"{room_types[i % len(room_types)]} {i+1}",
                capacity=random.choice([20, 30, 40, 50, 60]),
                equipment=["Projector", "Whiteboard"] + (["Computer"] if i % 3 == 0 else [])
            )
            rooms.append(room)
        
        # Generate students
        for i in range(config.students_count):
            student = Student(
                id=f"STU{i+1:03d}",
                name=f"Student {i+1}",
                subjects=[subjects[j].id for j in range(min(5, len(subjects))) if j % config.students_count == i]
            )
            students.append(student)
        
        # Generate time slots
        time_slots = []
        for day in self.days:
            for time_slot in self.time_slots:
                start_time, end_time = time_slot.split("-")
                time_slots.append(TimeSlot(
                    day=day,
                    start_time=start_time,
                    end_time=end_time
                ))
        
        return {
            "subjects": subjects,
            "teachers": teachers,
            "rooms": rooms,
            "students": students,
            "time_slots": time_slots
        }
    
    def generate_timetable(self, config: TimetableConfig) -> List[ScheduledClass]:
        """Generate a conflict-free timetable using a scheduling algorithm"""
        start_time = datetime.now()
        
        # Generate sample data if not provided
        if not config.subjects or not config.teachers or not config.rooms:
            data = self.generate_sample_data(config)
            config.subjects = data["subjects"]
            config.teachers = data["teachers"]
            config.rooms = data["rooms"]
            config.students = data["students"]
            config.time_slots = data["time_slots"]
        
        scheduled_classes = []
        
        # Track resource usage
        teacher_schedule = {teacher.id: set() for teacher in config.teachers}
        room_schedule = {room.id: set() for room in config.rooms}
        student_schedule = {student.id: set() for student in config.students}
        
        # Sort subjects by complexity (more hours first)
        sorted_subjects = sorted(config.subjects, key=lambda x: x.duration_hours, reverse=True)
        
        for subject in sorted_subjects:
            # Find teachers for this subject
            available_teachers = [t for t in config.teachers if subject.id in t.subjects]
            if not available_teachers:
                continue
            
            # Find suitable rooms
            suitable_rooms = [r for r in config.rooms if r.id in subject.required_rooms or not subject.required_rooms]
            if not suitable_rooms:
                suitable_rooms = config.rooms
            
            # Find students taking this subject
            interested_students = [s for s in config.students if subject.id in s.subjects]
            if not interested_students:
                interested_students = config.students[:10]  # Default to first 10 students
            
            # Schedule classes for this subject
            classes_to_schedule = subject.duration_hours
            
            for _ in range(classes_to_schedule):
                scheduled = False
                attempts = 0
                
                while not scheduled and attempts < 100:
                    # Random time slot
                    day = random.choice(self.days)
                    time_slot = random.choice(self.time_slots)
                    slot_key = f"{day}_{time_slot}"
                    
                    # Check teacher availability
                    teacher = random.choice(available_teachers)
                    if slot_key in teacher_schedule[teacher.id]:
                        attempts += 1
                        continue
                    
                    # Check room availability
                    room = random.choice(suitable_rooms)
                    if slot_key in room_schedule[room.id]:
                        attempts += 1
                        continue
                    
                    # Check student availability
                    students_conflicted = False
                    for student in interested_students[:20]:  # Limit to 20 students per class
                        if slot_key in student_schedule[student.id]:
                            students_conflicted = True
                            break
                    
                    if students_conflicted:
                        attempts += 1
                        continue
                    
                    # Check teacher daily hour limit
                    teacher_daily_slots = sum(1 for s in teacher_schedule[teacher.id] if s.startswith(day))
                    if teacher_daily_slots >= teacher.max_hours_per_day:
                        attempts += 1
                        continue
                    
                    # Schedule the class
                    start_time_str, end_time_str = time_slot.split("-")
                    scheduled_class = ScheduledClass(
                        id=str(uuid.uuid4()),
                        subject_id=subject.id,
                        teacher_id=teacher.id,
                        room_id=room.id,
                        student_group_ids=[s.id for s in interested_students[:20]],
                        day=day,
                        start_time=start_time_str,
                        end_time=end_time_str
                    )
                    
                    scheduled_classes.append(scheduled_class)
                    
                    # Mark resources as used
                    teacher_schedule[teacher.id].add(slot_key)
                    room_schedule[room.id].add(slot_key)
                    for student in interested_students[:20]:
                        student_schedule[student.id].add(slot_key)
                    
                    scheduled = True
                
                if not scheduled:
                    print(f"Warning: Could not schedule class for subject {subject.name}")
        
        return scheduled_classes
