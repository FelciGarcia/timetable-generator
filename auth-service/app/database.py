import sqlite3
import json
from datetime import datetime
from typing import List, Optional
from models import User, UserRole

class Database:
    def __init__(self, db_path: str = "auth.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        # Create default admin user if not exists
        cursor.execute('SELECT COUNT(*) FROM users WHERE role = ?', (UserRole.ADMIN,))
        admin_count = cursor.fetchone()[0]
        
        if admin_count == 0:
            from security import get_password_hash
            admin_user = User(
                id="admin-001",
                username="admin",
                email="admin@timetable.com",
                full_name="System Administrator",
                role=UserRole.ADMIN
            )
            
            cursor.execute('''
                INSERT INTO users 
                (id, username, email, full_name, password_hash, role, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                admin_user.id,
                admin_user.username,
                admin_user.email,
                admin_user.full_name,
                get_password_hash("admin"),  # Default password
                admin_user.role,
                admin_user.is_active,
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
        
        # Create sample faculty user
        cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ("faculty1",))
        faculty_count = cursor.fetchone()[0]
        
        if faculty_count == 0:
            from security import get_password_hash
            faculty_user = User(
                id="faculty-001",
                username="faculty1",
                email="faculty1@timetable.com",
                full_name="John Doe",
                role=UserRole.FACULTY
            )
            
            cursor.execute('''
                INSERT INTO users 
                (id, username, email, full_name, password_hash, role, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                faculty_user.id,
                faculty_user.username,
                faculty_user.email,
                faculty_user.full_name,
                get_password_hash("faculty"),
                faculty_user.role,
                faculty_user.is_active,
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
        
        # Create sample student user
        cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ("student1",))
        student_count = cursor.fetchone()[0]
        
        if student_count == 0:
            from security import get_password_hash
            student_user = User(
                id="student-001",
                username="student1",
                email="student1@timetable.com",
                full_name="Jane Smith",
                role=UserRole.STUDENT
            )
            
            cursor.execute('''
                INSERT INTO users 
                (id, username, email, full_name, password_hash, role, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                student_user.id,
                student_user.username,
                student_user.email,
                student_user.full_name,
                get_password_hash("student"),
                student_user.role,
                student_user.is_active,
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
        
        conn.commit()
        conn.close()
    
    def create_user(self, user: User, password_hash: str) -> bool:
        """Create a new user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO users 
                (id, username, email, full_name, password_hash, role, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user.id,
                user.username,
                user.email,
                user.full_name,
                password_hash,
                user.role,
                user.is_active,
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError as e:
            print(f"Error creating user: {e}")
            return False
        except Exception as e:
            print(f"Error creating user: {e}")
            return False
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, email, full_name, role, is_active
                FROM users WHERE username = ? AND is_active = 1
            ''', (username,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return User(
                    id=row[0],
                    username=row[1],
                    email=row[2],
                    full_name=row[3],
                    role=UserRole(row[4]),
                    is_active=bool(row[5])
                )
            return None
        except Exception as e:
            print(f"Error getting user: {e}")
            return None
    
    def get_user_password_hash(self, username: str) -> Optional[str]:
        """Get user password hash for verification"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT password_hash FROM users WHERE username = ? AND is_active = 1
            ''', (username,))
            
            row = cursor.fetchone()
            conn.close()
            
            return row[0] if row else None
        except Exception as e:
            print(f"Error getting password hash: {e}")
            return None
    
    def get_all_users(self) -> List[User]:
        """Get all users"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, email, full_name, role, is_active
                FROM users ORDER BY created_at DESC
            ''')
            
            rows = cursor.fetchall()
            conn.close()
            
            users = []
            for row in rows:
                users.append(User(
                    id=row[0],
                    username=row[1],
                    email=row[2],
                    full_name=row[3],
                    role=UserRole(row[4]),
                    is_active=bool(row[5])
                ))
            
            return users
        except Exception as e:
            print(f"Error getting all users: {e}")
            return []
    
    def update_user(self, user_id: str, updates: dict) -> bool:
        """Update user information"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            set_clauses = []
            values = []
            
            for key, value in updates.items():
                if key in ['email', 'full_name', 'role', 'is_active']:
                    set_clauses.append(f"{key} = ?")
                    values.append(value)
            
            if not set_clauses:
                return False
            
            set_clauses.append("updated_at = ?")
            values.append(datetime.now().isoformat())
            values.append(user_id)
            
            cursor.execute(f'''
                UPDATE users SET {", ".join(set_clauses)} WHERE id = ?
            ''', values)
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error updating user: {e}")
            return False
    
    def delete_user(self, user_id: str) -> bool:
        """Soft delete user (set is_active to False)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users SET is_active = 0, updated_at = ? WHERE id = ?
            ''', (datetime.now().isoformat(), user_id))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error deleting user: {e}")
            return False
