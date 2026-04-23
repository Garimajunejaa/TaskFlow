from datetime import datetime
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from pydantic import BaseModel, ValidationError, validator
from typing import Optional
from app import db
from app.models import Task, TaskPriority, TaskStatus
# from app.services.ai_service import AIService  # Temporarily disabled due to missing OpenAI package
from app.api import api_bp

class TaskCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Optional[str] = "medium"
    due_date: Optional[str] = None
    
    @validator('title')
    def validate_title(cls, v):
        if not v or len(v.strip()) < 3:
            raise ValueError('Title must be at least 3 characters long')
        return v.strip()
    
    @validator('priority')
    def validate_priority(cls, v):
        if v and v not in [p.value for p in TaskPriority]:
            raise ValueError(f'Priority must be one of: {[p.value for p in TaskPriority]}')
        return v
    
    @validator('due_date')
    def validate_due_date(cls, v):
        if v:
            try:
                datetime.fromisoformat(v.replace('Z', '+00:00'))
            except ValueError:
                raise ValueError('Invalid date format. Use ISO format.')
        return v

class TaskUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[str] = None
    
    @validator('status')
    def validate_status(cls, v):
        if v and v not in [s.value for s in TaskStatus]:
            raise ValueError(f'Status must be one of: {[s.value for s in TaskStatus]}')
        return v
    
    @validator('priority')
    def validate_priority(cls, v):
        if v and v not in [p.value for p in TaskPriority]:
            raise ValueError(f'Priority must be one of: {[p.value for p in TaskPriority]}')
        return v

@api_bp.route('/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    """Get all tasks for the current user"""
    user_id = get_jwt_identity()
    
    # Query parameters
    status = request.args.get('status')
    priority = request.args.get('priority')
    page = int(request.args.get('page', 1))
    per_page = min(int(request.args.get('per_page', 20)), 100)
    
    query = Task.query.filter_by(user_id=user_id)
    
    if status:
        query = query.filter_by(status=TaskStatus(status))
    if priority:
        query = query.filter_by(priority=TaskPriority(priority))
    
    tasks = query.order_by(Task.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'tasks': [task.to_dict() for task in tasks.items],
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': tasks.total,
            'pages': tasks.pages,
            'has_next': tasks.has_next,
            'has_prev': tasks.has_prev
        }
    })

@api_bp.route('/tasks', methods=['POST'])
@jwt_required()
def create_task():
    """Create a new task"""
    user_id = get_jwt_identity()
    
    try:
        data = TaskCreateRequest(**request.get_json())
    except ValidationError as e:
        return jsonify({'error': 'Validation failed', 'details': e.errors()}), 400
    
    try:
        # Parse due date
        due_date = None
        if data.due_date:
            due_date = datetime.fromisoformat(data.due_date.replace('Z', '+00:00'))
        
        # Create task
        task = Task(
            title=data.title,
            description=data.description,
            priority=TaskPriority(data.priority),
            due_date=due_date,
            user_id=user_id
        )
        
        db.session.add(task)
        db.session.commit()
        
        # Get AI suggestions asynchronously
        # try:
        #     ai_service = AIService()
        #     ai_suggestions = ai_service.analyze_task(task.title, task.description)
        #     
        #     if ai_suggestions:
        #         task.ai_suggested_priority = ai_suggestions.get('suggested_priority')
        #         task.ai_category = ai_suggestions.get('category')
        #         task.ai_estimated_hours = ai_suggestions.get('estimated_hours')
        #         db.session.commit()
        # except Exception as ai_error:
        #     # Log AI error but don't fail the task creation
        #     print(f"AI analysis failed: {ai_error}")
        
        return jsonify({
            'message': 'Task created successfully',
            'task': task.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create task'}), 500

@api_bp.route('/tasks/<task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    """Get a specific task"""
    user_id = get_jwt_identity()
    
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    return jsonify({'task': task.to_dict()})

@api_bp.route('/tasks/<task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    """Update a specific task"""
    user_id = get_jwt_identity()
    
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    try:
        data = TaskUpdateRequest(**request.get_json())
    except ValidationError as e:
        return jsonify({'error': 'Validation failed', 'details': e.errors()}), 400
    
    try:
        # Update fields
        if data.title:
            task.title = data.title
        if data.description is not None:
            task.description = data.description
        if data.status:
            if data.status == 'completed':
                task.mark_completed()
            elif data.status == 'in_progress':
                task.mark_in_progress()
            elif data.status == 'todo':
                task.mark_todo()
        if data.priority:
            task.update_priority(TaskPriority(data.priority))
        if data.due_date:
            task.due_date = datetime.fromisoformat(data.due_date.replace('Z', '+00:00'))
        elif data.due_date == '':
            task.due_date = None
        
        db.session.commit()
        
        return jsonify({
            'message': 'Task updated successfully',
            'task': task.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update task'}), 500

@api_bp.route('/tasks/<task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """Delete a specific task"""
    user_id = get_jwt_identity()
    
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    try:
        db.session.delete(task)
        db.session.commit()
        
        return jsonify({'message': 'Task deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete task'}), 500

@api_bp.route('/tasks/stats', methods=['GET'])
@jwt_required()
def get_task_stats():
    """Get task statistics for the current user"""
    user_id = get_jwt_identity()
    
    tasks = Task.query.filter_by(user_id=user_id).all()
    
    stats = {
        'total': len(tasks),
        'by_status': {},
        'by_priority': {},
        'overdue': 0,
        'completed_this_week': 0
    }
    
    # Count by status
    for status in TaskStatus:
        stats['by_status'][status.value] = len([t for t in tasks if t.status == status])
    
    # Count by priority
    for priority in TaskPriority:
        stats['by_priority'][priority.value] = len([t for t in tasks if t.priority == priority])
    
    # Count overdue tasks
    stats['overdue'] = len([t for t in tasks if t.is_overdue()])
    
    # Count completed this week
    week_ago = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = week_ago.replace(day=week_ago.day - 7)
    stats['completed_this_week'] = len([
        t for t in tasks 
        if t.status == TaskStatus.COMPLETED and t.completed_at and t.completed_at >= week_ago
    ])
    
    return jsonify({'stats': stats})
