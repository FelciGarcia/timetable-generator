import sqlite3
import json
from datetime import datetime
from typing import List, Optional
from models import Timetable, TimetableConfig, ScheduledClass

class Database:
    def __init__(self, db_path: str = "timetable.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create timetables table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS timetables (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                config TEXT NOT NULL,
                scheduled_classes TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_timetable(self, timetable: Timetable) -> bool:
        """Save a timetable to the database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO timetables 
                (id, name, config, scheduled_classes, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                timetable.id,
                timetable.name,
                timetable.config.json(),
                json.dumps([cls.dict() for cls in timetable.scheduled_classes]),
                timetable.created_at.isoformat(),
                timetable.updated_at.isoformat()
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving timetable: {e}")
            return False
    
    def get_timetable(self, timetable_id: str) -> Optional[Timetable]:
        """Retrieve a timetable by ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, name, config, scheduled_classes, created_at, updated_at
                FROM timetables WHERE id = ?
            ''', (timetable_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                config_dict = json.loads(row[2])
                scheduled_classes_data = json.loads(row[3])
                
                config = TimetableConfig(**config_dict)
                scheduled_classes = [ScheduledClass(**cls) for cls in scheduled_classes_data]
                
                return Timetable(
                    id=row[0],
                    name=row[1],
                    config=config,
                    scheduled_classes=scheduled_classes,
                    created_at=datetime.fromisoformat(row[4]),
                    updated_at=datetime.fromisoformat(row[5])
                )
            return None
        except Exception as e:
            print(f"Error retrieving timetable: {e}")
            return None
    
    def get_all_timetables(self) -> List[Timetable]:
        """Retrieve all timetables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, name, config, scheduled_classes, created_at, updated_at
                FROM timetables ORDER BY created_at DESC
            ''')
            
            rows = cursor.fetchall()
            conn.close()
            
            timetables = []
            for row in rows:
                try:
                    config_dict = json.loads(row[2])
                    scheduled_classes_data = json.loads(row[3])
                    
                    config = TimetableConfig(**config_dict)
                    scheduled_classes = [ScheduledClass(**cls) for cls in scheduled_classes_data]
                    
                    timetables.append(Timetable(
                        id=row[0],
                        name=row[1],
                        config=config,
                        scheduled_classes=scheduled_classes,
                        created_at=datetime.fromisoformat(row[4]),
                        updated_at=datetime.fromisoformat(row[5])
                    ))
                except Exception as e:
                    print(f"Error parsing timetable {row[0]}: {e}")
                    continue
            
            return timetables
        except Exception as e:
            print(f"Error retrieving all timetables: {e}")
            return []
    
    def delete_timetable(self, timetable_id: str) -> bool:
        """Delete a timetable by ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM timetables WHERE id = ?', (timetable_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error deleting timetable: {e}")
            return False
