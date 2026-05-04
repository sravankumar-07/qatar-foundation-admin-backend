from functools import wraps
from flask import jsonify
from flask_login import current_user

def ownership_required(get_resource_func):
    """
    Decorator to verify resource ownership before allowing operations.
    get_resource_func should be a function that takes resource_id and returns (resource, error)
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(resource_id, *args, **kwargs):
            resource, error = get_resource_func(resource_id, current_user.id)
            
            if error:
                if error == "Opportunity not found":
                    return jsonify({'error': error, 'status': 404}), 404
                else:
                    return jsonify({'error': error, 'status': 403}), 403
            
            return f(resource_id, *args, **kwargs)
        return decorated_function
    return decorator
