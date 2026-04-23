from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import User, Task
from app.api import api_bp

@api_bp.route('/users/profile', methods=['GET'])
@jwt_required()
def get_user_profile():
    """Get user profile with task statistics"""
    user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Get user's task statistics
    tasks = Task.query.filter_by(user_id=user_id).all()
    
    profile = user.to_dict()
    profile['task_stats'] = {
        'total_tasks': len(tasks),
        'completed_tasks': len([t for t in tasks if t.status.value == 'completed']),
        'pending_tasks': len([t for t in tasks if t.status.value == 'todo']),
        'in_progress_tasks': len([t for t in tasks if t.status.value == 'in_progress']),
    }
    
    return jsonify({'profile': profile})
