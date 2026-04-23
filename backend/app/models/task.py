from datetime import datetime
from enum import Enum
from app import db
import uuid

class TaskStatus(Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

class TaskPriority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class Task(db.Model):
    __tablename__ = 'tasks'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.Enum(TaskStatus), default=TaskStatus.TODO, nullable=False)
    priority = db.Column(db.Enum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False, index=True)
    due_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # AI-generated fields
    ai_suggested_priority = db.Column(db.Enum(TaskPriority))
    ai_category = db.Column(db.String(50))
    ai_estimated_hours = db.Column(db.Float)
    
    def __init__(self, title, user_id, description=None, priority=TaskPriority.MEDIUM, due_date=None):
        self.title = title.strip()
        self.user_id = user_id
        self.description = description.strip() if description else None
        self.priority = priority
        self.due_date = due_date
    
    def mark_completed(self):
        """Mark task as completed"""
        self.status = TaskStatus.COMPLETED
        self.completed_at = datetime.utcnow()
    
    def mark_in_progress(self):
        """Mark task as in progress"""
        self.status = TaskStatus.IN_PROGRESS
        self.completed_at = None
    
    def mark_todo(self):
        """Mark task as todo"""
        self.status = TaskStatus.TODO
        self.completed_at = None
    
    def update_priority(self, new_priority):
        """Update task priority"""
        if new_priority in TaskPriority:
            self.priority = new_priority
    
    def is_overdue(self):
        """Check if task is overdue"""
        if self.due_date and self.status != TaskStatus.COMPLETED:
            return datetime.utcnow() > self.due_date
        return False
    
    def to_dict(self):
        """Convert task to dictionary representation"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status.value,
            'priority': self.priority.value,
            'user_id': self.user_id,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'is_overdue': self.is_overdue(),
            'ai_suggested_priority': self.ai_suggested_priority.value if self.ai_suggested_priority else None,
            'ai_category': self.ai_category,
            'ai_estimated_hours': self.ai_estimated_hours
        }
    
    def __repr__(self):
        return f'<Task {self.title}>'
