from flask import Blueprint, request, jsonify,current_app
from database import mongo
from flask_bcrypt import Bcrypt
import jwt
from datetime import datetime,timedelta

auth_bp=Blueprint('auth',__name__)
bcrypt=Bcrypt()

@auth_bp.route('/register',methods=['POST'])
def register():
    data=request.get_json()
    name,email,password,role=data.get('name'),data.get('email'),data.get('password'),data.get('role').strip().lower()
    if role not in ['farmer', 'buyer']:
        return jsonify({"error": "Invalid role"}), 400
    

    if not all([name,email,password,role]):
        return jsonify({"error":"All fields required"}),400
    
    db=mongo.db
    if db.users.find_one({"email":email}):
        return jsonify({"error":"Email already registered"}),409
    
    hashed_pw=bcrypt.generate_password_hash(password).decode('utf-8')
    db.users.insert_one({
        "name":name,
        "email":email,
        "password":hashed_pw,
        "role":role,
        "createdAt":datetime.utcnow()
    })
    return jsonify({"message":"User registered successfully"},{"user": {"name": name, "email": email, "role": role}}),201

@auth_bp.route("/login",methods=["POST"])
def login():
    data=request.get_json()
    email, password = data.get('email'), data.get('password')

    db = mongo.db
    user = db.users.find_one({"email": email})
    if not user or not bcrypt.check_password_hash(user['password'], password):
        return jsonify({"error": "Invalid credentials"}), 401
    
    token=jwt.encode({
        "user_id": str(user['_id']),
        "email": user['email'],
        "role":user['role'],
        "exp": datetime.utcnow() +timedelta(days=7)
    },current_app.config['SECRET_KEY'],algorithm="HS256")
    return jsonify({"token": token, "message": "Login successful","role":user["role"]}), 200
