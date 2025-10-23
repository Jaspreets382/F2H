from functools import wraps
from bson import ObjectId
from flask import request, jsonify
import jwt
from config import SECRET_KEY
from database import mongo

def token_required(role=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            token = None
            if 'Authorization' in request.headers:
                auth_header = request.headers.get("Authorization", "")
                token = auth_header.split(" ")[1] if " " in auth_header else auth_header    #indent

            
            if not token:
                return jsonify({'success': False, 'message': 'Token missing!'}), 401

            try:
                data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
                current_user = mongo.db.users.find_one({'_id': ObjectId(data['user_id'])})
                if not current_user:
                    return jsonify({'success': False, 'message': 'User not found!'}), 404

                # ✅ Role check
                if role and current_user.get('role') != role:
                    return jsonify({'success': False, 'message': 'Access denied for this role'}), 403

            except Exception as e:
                return jsonify({'success': False, 'message': 'Invalid or expired token', 'error': str(e)}), 401

            return f(current_user, *args, **kwargs)
        return wrapper
    return decorator