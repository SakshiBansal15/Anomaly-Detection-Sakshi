# from flask import Flask, request, jsonify
# from flask_cors import CORS
# from flask_sqlalchemy import SQLAlchemy
# from flask_socketio import SocketIO, emit, join_room, leave_room
# from datetime import datetime, timedelta
# from werkzeug.security import generate_password_hash, check_password_hash
# import jwt
# from functools import wraps
# import requests
# from sqlalchemy import event, or_, and_
# from sqlalchemy.engine import Engine
# import sqlite3
# import os

# app = Flask(__name__)
# CORS(app, resources={r"/*": {"origins": "*"}})

# # Configuration
# app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-this-in-production')
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///enterprise.db'
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
#     "connect_args": {"check_same_thread": False, "timeout": 30}
# }

# db = SQLAlchemy(app)
# socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# # SQLite optimizations
# @event.listens_for(Engine, "connect")
# def set_sqlite_pragma(dbapi_connection, connection_record):
#     if isinstance(dbapi_connection, sqlite3.Connection):
#         cursor = dbapi_connection.cursor()
#         cursor.execute("PRAGMA journal_mode=WAL;")
#         cursor.execute("PRAGMA busy_timeout=30000;")
#         cursor.close()

# # ==================== MODELS ====================

# class User(db.Model):
#     __tablename__ = 'user'
#     id = db.Column(db.Integer, primary_key=True)
#     username = db.Column(db.String(80), unique=True, nullable=False)
#     email = db.Column(db.String(120), unique=True, nullable=False)
#     password = db.Column(db.String(200), nullable=False)
#     full_name = db.Column(db.String(120))
#     department = db.Column(db.String(100))
#     role = db.Column(db.String(20), default='employee')
#     is_active = db.Column(db.Boolean, default=True)
#     is_online = db.Column(db.Boolean, default=False)
#     last_login = db.Column(db.DateTime)
#     last_seen = db.Column(db.DateTime)
#     risk_score = db.Column(db.Integer, default=0)
#     avatar_color = db.Column(db.String(7), default='#667eea')
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)

# class Team(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(100), nullable=False)
#     description = db.Column(db.String(500))
#     created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)

# class TeamMember(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     team_id = db.Column(db.Integer, db.ForeignKey('team.id'))
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
#     role = db.Column(db.String(20), default='member')
#     joined_at = db.Column(db.DateTime, default=datetime.utcnow)

# class Message(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     sender_id = db.Column(db.Integer, db.ForeignKey('user.id'))
#     receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
#     team_id = db.Column(db.Integer, db.ForeignKey('team.id'), nullable=True)
#     content = db.Column(db.Text, nullable=False)
#     message_type = db.Column(db.String(20), default='text')
#     is_read = db.Column(db.Boolean, default=False)
#     timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# class Notification(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
#     title = db.Column(db.String(200))
#     message = db.Column(db.String(500))
#     type = db.Column(db.String(50))
#     is_read = db.Column(db.Boolean, default=False)
#     link = db.Column(db.String(200))
#     timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# class LoginAttempt(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
#     username = db.Column(db.String(80), nullable=False)
#     ip_address = db.Column(db.String(50))
#     device_info = db.Column(db.String(200))
#     location = db.Column(db.String(100))
#     status = db.Column(db.String(20))
#     timestamp = db.Column(db.DateTime, default=datetime.utcnow)
#     is_suspicious = db.Column(db.Boolean, default=False)

# class FileAccess(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
#     username = db.Column(db.String(80), nullable=False)
#     file_path = db.Column(db.String(500), nullable=False)
#     action = db.Column(db.String(20))
#     risk_level = db.Column(db.String(20))
#     timestamp = db.Column(db.DateTime, default=datetime.utcnow)
#     is_authorized = db.Column(db.Boolean, default=True)

# class Activity(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
#     activity_type = db.Column(db.String(50))
#     description = db.Column(db.String(500))
#     timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# # ==================== MIDDLEWARE ====================

# def token_required(f):
#     @wraps(f)
#     def decorated(*args, **kwargs):
#         token = request.headers.get('Authorization')
#         if not token:
#             return jsonify({'message': 'Token is missing'}), 401
#         try:
#             token = token.split(' ')[1]
#             data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
#             current_user = User.query.get(data['user_id'])
#             if not current_user:
#                 return jsonify({'message': 'User not found'}), 401
#         except Exception as e:
#             return jsonify({'message': 'Token is invalid'}), 401
#         return f(current_user, *args, **kwargs)
#     return decorated

# def admin_required(f):
#     @wraps(f)
#     def decorated(current_user, *args, **kwargs):
#         if not current_user or current_user.role != 'admin':
#             return jsonify({'message': 'Admin access required'}), 403
#         return f(current_user, *args, **kwargs)
#     return decorated

# # ==================== HELPER FUNCTIONS ====================

# def get_location_from_ip(ip):
#     try:
#         if ip in ['127.0.0.1', 'localhost']:
#             return 'Local Network'
#         response = requests.get(f'http://ip-api.com/json/{ip}', timeout=3)
#         data = response.json()
#         return f"{data.get('city', 'Unknown')}, {data.get('country', 'Unknown')}"
#     except Exception:
#         return 'Unknown'

# def detect_suspicious_login(user, ip, device):
#     recent_logins = LoginAttempt.query.filter(
#         LoginAttempt.user_id == user.id,
#         LoginAttempt.status.in_(['success', 'suspicious'])
#     ).order_by(LoginAttempt.timestamp.desc()).limit(5).all()

#     if not recent_logins:
#         return False

#     recent_ips = [login.ip_address for login in recent_logins]
#     recent_devices = [login.device_info for login in recent_logins]

#     if ip not in recent_ips or device not in recent_devices:
#         return True
#     return False

# def calculate_risk_score(user):
#     one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    
#     failed_logins = LoginAttempt.query.filter(
#         LoginAttempt.user_id == user.id,
#         LoginAttempt.status == 'failed',
#         LoginAttempt.timestamp > one_hour_ago
#     ).count()
    
#     unauthorized_access = FileAccess.query.filter(
#         FileAccess.user_id == user.id,
#         FileAccess.is_authorized == False,
#         FileAccess.timestamp > one_hour_ago
#     ).count()
    
#     suspicious_logins = LoginAttempt.query.filter(
#         LoginAttempt.user_id == user.id,
#         LoginAttempt.is_suspicious == True,
#         LoginAttempt.timestamp > one_hour_ago
#     ).count()
    
#     risk_score = (failed_logins * 10) + (unauthorized_access * 25) + (suspicious_logins * 15)
#     return min(risk_score, 100)

# def create_notification(user_id, title, message, notif_type='info', link=None):
#     notification = Notification(
#         user_id=user_id,
#         title=title,
#         message=message,
#         type=notif_type,
#         link=link
#     )
#     db.session.add(notification)
#     db.session.commit()
    
#     # Emit real-time notification
#     socketio.emit('new_notification', {
#         'id': notification.id,
#         'title': notification.title,
#         'message': notification.message,
#         'type': notification.type,
#         'timestamp': notification.timestamp.isoformat()
#     }, room=f'user_{user_id}')

# # ==================== AUTH ROUTES ====================

# @app.route('/')
# def home():
#     return jsonify({"message": "Enterprise Platform API Running", "status": "ok"})

# @app.route('/api/register', methods=['POST'])
# def register():
#     data = request.json or {}
    
#     if not all(k in data for k in ['username', 'email', 'password', 'full_name']):
#         return jsonify({'message': 'Missing required fields'}), 400
    
#     if User.query.filter_by(username=data['username']).first():
#         return jsonify({'message': 'Username already exists'}), 400
    
#     if User.query.filter_by(email=data['email']).first():
#         return jsonify({'message': 'Email already exists'}), 400
    
#     hashed_password = generate_password_hash(data['password'])
#     new_user = User(
#         username=data['username'],
#         email=data['email'],
#         password=hashed_password,
#         full_name=data['full_name'],
#         department=data.get('department', 'General'),
#         role=data.get('role', 'employee'),
#         avatar_color=data.get('avatar_color', '#667eea')
#     )
    
#     try:
#         db.session.add(new_user)
#         db.session.commit()
#         return jsonify({'message': 'User registered successfully'}), 201
#     except Exception as e:
#         db.session.rollback()
#         return jsonify({'message': 'Registration failed', 'error': str(e)}), 500

# @app.route('/api/login', methods=['POST'])
# def login():
#     data = request.json or {}
#     ip = request.remote_addr or '127.0.0.1'
#     device = request.headers.get('User-Agent', 'Unknown')
#     location = get_location_from_ip(ip)
    
#     user = User.query.filter_by(username=data.get('username')).first()
    
#     if not user or not check_password_hash(user.password, data.get('password', '')):
#         attempt = LoginAttempt(
#             user_id=user.id if user else None,
#             username=data.get('username', ''),
#             ip_address=ip,
#             device_info=device,
#             location=location,
#             status='failed'
#         )
#         db.session.add(attempt)
#         db.session.commit()
        
#         if user:
#             user.risk_score = calculate_risk_score(user)
#             db.session.commit()
        
#         return jsonify({'message': 'Invalid credentials'}), 401
    
#     if not user.is_active:
#         return jsonify({'message': 'Account is suspended'}), 403
    
#     is_suspicious = detect_suspicious_login(user, ip, device)
    
#     attempt = LoginAttempt(
#         user_id=user.id,
#         username=user.username,
#         ip_address=ip,
#         device_info=device,
#         location=location,
#         status='success' if not is_suspicious else 'suspicious',
#         is_suspicious=is_suspicious
#     )
#     db.session.add(attempt)
    
#     user.last_login = datetime.utcnow()
#     user.last_seen = datetime.utcnow()
#     user.is_online = True
#     user.risk_score = calculate_risk_score(user)
#     db.session.commit()
    
#     if is_suspicious:
#         create_notification(
#             user.id,
#             'Suspicious Login Detected',
#             f'New login from {location} on {device[:50]}',
#             'warning'
#         )
    
#     token = jwt.encode({
#         'user_id': user.id,
#         'username': user.username,
#         'role': user.role,
#         'exp': datetime.utcnow() + timedelta(hours=24)
#     }, app.config['SECRET_KEY'], algorithm='HS256')
    
#     return jsonify({
#         'token': token,
#         'user': {
#             'id': user.id,
#             'username': user.username,
#             'full_name': user.full_name,
#             'email': user.email,
#             'role': user.role,
#             'department': user.department,
#             'avatar_color': user.avatar_color,
#             'is_suspicious': is_suspicious
#         }
#     }), 200

# # ==================== USER ROUTES ====================

# @app.route('/api/users', methods=['GET'])
# @token_required
# def get_users(current_user):
#     users = User.query.filter(User.id != current_user.id).all()
#     return jsonify({
#         'users': [{
#             'id': u.id,
#             'username': u.username,
#             'full_name': u.full_name,
#             'email': u.email,
#             'department': u.department,
#             'role': u.role,
#             'is_online': u.is_online,
#             'last_seen': u.last_seen.isoformat() if u.last_seen else None,
#             'avatar_color': u.avatar_color
#         } for u in users]
#     }), 200

# @app.route('/api/users/online', methods=['GET'])
# @token_required
# def get_online_users(current_user):
#     users = User.query.filter(User.is_online == True, User.id != current_user.id).all()
#     return jsonify({
#         'users': [{
#             'id': u.id,
#             'username': u.username,
#             'full_name': u.full_name,
#             'department': u.department,
#             'avatar_color': u.avatar_color
#         } for u in users]
#     }), 200

# @app.route('/api/profile', methods=['GET'])
# @token_required
# def get_profile(current_user):
#     return jsonify({
#         'id': current_user.id,
#         'username': current_user.username,
#         'full_name': current_user.full_name,
#         'email': current_user.email,
#         'department': current_user.department,
#         'role': current_user.role,
#         'avatar_color': current_user.avatar_color,
#         'is_online': current_user.is_online,
#         'risk_score': current_user.risk_score
#     }), 200

# # ==================== TEAM ROUTES ====================

# @app.route('/api/teams', methods=['GET'])
# @token_required
# def get_teams(current_user):
#     team_members = TeamMember.query.filter_by(user_id=current_user.id).all()
#     teams = []
    
#     for tm in team_members:
#         team = Team.query.get(tm.team_id)
#         if team:
#             member_count = TeamMember.query.filter_by(team_id=team.id).count()
#             teams.append({
#                 'id': team.id,
#                 'name': team.name,
#                 'description': team.description,
#                 'member_count': member_count,
#                 'created_at': team.created_at.isoformat()
#             })
    
#     return jsonify({'teams': teams}), 200

# @app.route('/api/teams', methods=['POST'])
# @token_required
# def create_team(current_user):
#     data = request.json or {}
    
#     if not data.get('name'):
#         return jsonify({'message': 'Team name is required'}), 400
    
#     team = Team(
#         name=data['name'],
#         description=data.get('description', ''),
#         created_by=current_user.id
#     )
    
#     try:
#         db.session.add(team)
#         db.session.commit()
        
#         # Add creator as admin member
#         creator_member = TeamMember(
#             team_id=team.id,
#             user_id=current_user.id,
#             role='admin'
#         )
#         db.session.add(creator_member)
        
#         # Add selected members from frontend
#         member_ids = data.get('member_ids', [])
#         if member_ids and isinstance(member_ids, list):
#             for user_id in member_ids:
#                 # Skip if it's the creator (already added)
#                 if user_id == current_user.id:
#                     continue
                    
#                 # Verify user exists
#                 user = User.query.get(user_id)
#                 if user:
#                     team_member = TeamMember(
#                         team_id=team.id,
#                         user_id=user_id,
#                         role='member'
#                     )
#                     db.session.add(team_member)
                    
#                     # Send notification to added member
#                     create_notification(
#                         user_id,
#                         'Added to Team',
#                         f'{current_user.full_name} added you to team "{team.name}"',
#                         'info'
#                     )
        
#         db.session.commit()
        
#         # Get updated member count
#         member_count = TeamMember.query.filter_by(team_id=team.id).count()
        
#         return jsonify({
#             'message': 'Team created successfully',
#             'team': {
#                 'id': team.id,
#                 'name': team.name,
#                 'description': team.description,
#                 'member_count': member_count
#             }
#         }), 201
#     except Exception as e:
#         db.session.rollback()
#         return jsonify({'message': 'Failed to create team', 'error': str(e)}), 500

# @app.route('/api/teams/<int:team_id>/members', methods=['GET'])
# @token_required
# def get_team_members(current_user, team_id):
#     # Check if user is member of this team
#     is_member = TeamMember.query.filter_by(
#         team_id=team_id,
#         user_id=current_user.id
#     ).first()
    
#     if not is_member:
#         return jsonify({'message': 'You are not a member of this team'}), 403
    
#     members = db.session.query(User, TeamMember).join(
#         TeamMember, User.id == TeamMember.user_id
#     ).filter(TeamMember.team_id == team_id).all()
    
#     return jsonify({
#         'members': [{
#             'id': user.id,
#             'username': user.username,
#             'full_name': user.full_name,
#             'department': user.department,
#             'role': member.role,
#             'avatar_color': user.avatar_color,
#             'is_online': user.is_online,
#             'joined_at': member.joined_at.isoformat()
#         } for user, member in members]
#     }), 200

# @app.route('/api/teams/<int:team_id>/add-member', methods=['POST'])
# @token_required
# def add_team_member(current_user, team_id):
#     data = request.json or {}
#     user_id = data.get('user_id')
    
#     if not user_id:
#         return jsonify({'message': 'User ID is required'}), 400
    
#     # Check if current user is admin of this team
#     admin_member = TeamMember.query.filter_by(
#         team_id=team_id,
#         user_id=current_user.id,
#         role='admin'
#     ).first()
    
#     if not admin_member:
#         return jsonify({'message': 'Only team admins can add members'}), 403
    
#     # Check if user already in team
#     existing_member = TeamMember.query.filter_by(
#         team_id=team_id,
#         user_id=user_id
#     ).first()
    
#     if existing_member:
#         return jsonify({'message': 'User is already a member'}), 400
    
#     # Verify user exists
#     user = User.query.get(user_id)
#     if not user:
#         return jsonify({'message': 'User not found'}), 404
    
#     try:
#         team_member = TeamMember(
#             team_id=team_id,
#             user_id=user_id,
#             role='member'
#         )
#         db.session.add(team_member)
#         db.session.commit()
        
#         team = Team.query.get(team_id)
#         create_notification(
#             user_id,
#             'Added to Team',
#             f'{current_user.full_name} added you to team "{team.name}"',
#             'info'
#         )
        
#         return jsonify({'message': 'Member added successfully'}), 201
#     except Exception as e:
#         db.session.rollback()
#         return jsonify({'message': 'Failed to add member', 'error': str(e)}), 500

# @app.route('/api/teams/<int:team_id>/remove-member', methods=['POST'])
# @token_required
# def remove_team_member(current_user, team_id):
#     data = request.json or {}
#     user_id = data.get('user_id')
    
#     if not user_id:
#         return jsonify({'message': 'User ID is required'}), 400
    
#     # Check if current user is admin of this team
#     admin_member = TeamMember.query.filter_by(
#         team_id=team_id,
#         user_id=current_user.id,
#         role='admin'
#     ).first()
    
#     if not admin_member:
#         return jsonify({'message': 'Only team admins can remove members'}), 403
    
#     member = TeamMember.query.filter_by(
#         team_id=team_id,
#         user_id=user_id
#     ).first()
    
#     if not member:
#         return jsonify({'message': 'Member not found'}), 404
    
#     # Prevent removing the last admin
#     if member.role == 'admin':
#         admin_count = TeamMember.query.filter_by(
#             team_id=team_id,
#             role='admin'
#         ).count()
#         if admin_count <= 1:
#             return jsonify({'message': 'Cannot remove the last admin'}), 400
    
#     try:
#         db.session.delete(member)
#         db.session.commit()
        
#         team = Team.query.get(team_id)
#         create_notification(
#             user_id,
#             'Removed from Team',
#             f'You were removed from team "{team.name}"',
#             'warning'
#         )
        
#         return jsonify({'message': 'Member removed successfully'}), 200
#     except Exception as e:
#         db.session.rollback()
#         return jsonify({'message': 'Failed to remove member', 'error': str(e)}), 500

# # ==================== MESSAGE ROUTES ====================

# @app.route('/api/messages/direct/<int:user_id>', methods=['GET'])
# @token_required
# def get_direct_messages(current_user, user_id):
#     messages = Message.query.filter(
#         or_(
#             and_(Message.sender_id == current_user.id, Message.receiver_id == user_id),
#             and_(Message.sender_id == user_id, Message.receiver_id == current_user.id)
#         )
#     ).order_by(Message.timestamp.asc()).all()
    
#     # Mark messages as read
#     Message.query.filter(
#         Message.sender_id == user_id,
#         Message.receiver_id == current_user.id,
#         Message.is_read == False
#     ).update({'is_read': True})
#     db.session.commit()
    
#     return jsonify({
#         'messages': [{
#             'id': m.id,
#             'sender_id': m.sender_id,
#             'content': m.content,
#             'is_read': m.is_read,
#             'timestamp': m.timestamp.isoformat()
#         } for m in messages]
#     }), 200

# @app.route('/api/messages/team/<int:team_id>', methods=['GET'])
# @token_required
# def get_team_messages(current_user, team_id):
#     # Check if user is member of this team
#     is_member = TeamMember.query.filter_by(
#         team_id=team_id,
#         user_id=current_user.id
#     ).first()
    
#     if not is_member:
#         return jsonify({'message': 'You are not a member of this team'}), 403
    
#     messages = Message.query.filter_by(team_id=team_id).order_by(
#         Message.timestamp.asc()
#     ).all()
    
#     result = []
#     for m in messages:
#         sender = User.query.get(m.sender_id)
#         result.append({
#             'id': m.id,
#             'sender_id': m.sender_id,
#             'sender_name': sender.full_name if sender else 'Unknown',
#             'sender_username': sender.username if sender else 'unknown',
#             'sender_avatar': sender.avatar_color if sender else '#ccc',
#             'content': m.content,
#             'timestamp': m.timestamp.isoformat()
#         })
    
#     return jsonify({'messages': result}), 200

# @app.route('/api/messages/conversations', methods=['GET'])
# @token_required
# def get_conversations(current_user):
#     # Get all users current user has messaged with
#     sent = db.session.query(Message.receiver_id).filter(
#         Message.sender_id == current_user.id,
#         Message.receiver_id.isnot(None)
#     ).distinct()
    
#     received = db.session.query(Message.sender_id).filter(
#         Message.receiver_id == current_user.id
#     ).distinct()
    
#     user_ids = set([r[0] for r in sent] + [r[0] for r in received])
    
#     conversations = []
#     for user_id in user_ids:
#         user = User.query.get(user_id)
#         if not user:
#             continue
        
#         last_message = Message.query.filter(
#             or_(
#                 and_(Message.sender_id == current_user.id, Message.receiver_id == user_id),
#                 and_(Message.sender_id == user_id, Message.receiver_id == current_user.id)
#             )
#         ).order_by(Message.timestamp.desc()).first()
        
#         unread_count = Message.query.filter(
#             Message.sender_id == user_id,
#             Message.receiver_id == current_user.id,
#             Message.is_read == False
#         ).count()
        
#         conversations.append({
#             'user': {
#                 'id': user.id,
#                 'username': user.username,
#                 'full_name': user.full_name,
#                 'avatar_color': user.avatar_color,
#                 'is_online': user.is_online
#             },
#             'last_message': {
#                 'content': last_message.content if last_message else '',
#                 'timestamp': last_message.timestamp.isoformat() if last_message else None
#             },
#             'unread_count': unread_count
#         })
    
#     conversations.sort(key=lambda x: x['last_message']['timestamp'] or '', reverse=True)
    
#     return jsonify({'conversations': conversations}), 200

# # ==================== NOTIFICATION ROUTES ====================

# @app.route('/api/notifications', methods=['GET'])
# @token_required
# def get_notifications(current_user):
#     notifications = Notification.query.filter_by(
#         user_id=current_user.id
#     ).order_by(Notification.timestamp.desc()).limit(50).all()
    
#     return jsonify({
#         'notifications': [{
#             'id': n.id,
#             'title': n.title,
#             'message': n.message,
#             'type': n.type,
#             'is_read': n.is_read,
#             'link': n.link,
#             'timestamp': n.timestamp.isoformat()
#         } for n in notifications]
#     }), 200

# @app.route('/api/notifications/<int:notif_id>/read', methods=['POST'])
# @token_required
# def mark_notification_read(current_user, notif_id):
#     notification = Notification.query.get(notif_id)
#     if notification and notification.user_id == current_user.id:
#         notification.is_read = True
#         db.session.commit()
#         return jsonify({'message': 'Notification marked as read'}), 200
#     return jsonify({'message': 'Notification not found'}), 404

# # ==================== FILE ACCESS ROUTES ====================

# @app.route('/api/file-access', methods=['POST'])
# @token_required
# def file_access(current_user):
#     data = request.json or {}
#     file_path = data.get('file_path', '')
    
#     restricted_files = [
#         '/confidential/', '/admin/', '/hr/salary',
#         '/credentials', '/passwords'
#     ]
    
#     is_authorized = True
#     risk_level = 'low'
    
#     for restricted in restricted_files:
#         if restricted in file_path:
#             if current_user.role != 'admin':
#                 is_authorized = False
#                 risk_level = 'critical' if '/admin/' in file_path else 'high'
#             break
    
#     access = FileAccess(
#         user_id=current_user.id,
#         username=current_user.username,
#         file_path=file_path,
#         action='allowed' if is_authorized else 'denied',
#         risk_level=risk_level,
#         is_authorized=is_authorized
#     )
#     db.session.add(access)
    
#     if not is_authorized:
#         current_user.risk_score = calculate_risk_score(current_user)
#         create_notification(
#             current_user.id,
#             'Unauthorized Access Attempt',
#             f'Access denied to {file_path}',
#             'danger'
#         )
    
#     db.session.commit()
    
#     return jsonify({
#         'allowed': is_authorized,
#         'risk_level': risk_level,
#         'message': 'Access granted' if is_authorized else 'Access denied'
#     }), 200 if is_authorized else 403

# # ==================== ADMIN ROUTES ====================

# @app.route('/api/admin/dashboard', methods=['GET'])
# @token_required
# @admin_required
# def admin_dashboard(current_user):
#     total_users = User.query.count()
#     active_users = User.query.filter_by(is_active=True).count()
#     online_users = User.query.filter_by(is_online=True).count()
    
#     today = datetime.utcnow().date()
#     today_logins = LoginAttempt.query.filter(
#         db.func.date(LoginAttempt.timestamp) == today
#     ).count()
    
#     failed_logins = LoginAttempt.query.filter(
#         LoginAttempt.status == 'failed',
#         db.func.date(LoginAttempt.timestamp) == today
#     ).count()
    
#     blocked_files = FileAccess.query.filter(
#         FileAccess.is_authorized == False,
#         db.func.date(FileAccess.timestamp) == today
#     ).count()
    
#     risk_users = User.query.filter(User.risk_score > 50).count()
    
#     return jsonify({
#         'stats': {
#             'total_users': total_users,
#             'active_users': active_users,
#             'online_users': online_users,
#             'today_logins': today_logins,
#             'failed_logins': failed_logins,
#             'blocked_files': blocked_files,
#             'risk_users': risk_users
#         }
#     }), 200

# @app.route('/api/admin/login-attempts', methods=['GET'])
# @token_required
# @admin_required
# def get_login_attempts(current_user):
#     attempts = LoginAttempt.query.order_by(
#         LoginAttempt.timestamp.desc()
#     ).limit(100).all()
    
#     return jsonify({
#         'attempts': [{
#             'id': a.id,
#             'username': a.username,
#             'ip_address': a.ip_address,
#             'device_info': a.device_info,
#             'location': a.location,
#             'status': a.status,
#             'is_suspicious': a.is_suspicious,
#             'timestamp': a.timestamp.isoformat()
#         } for a in attempts]
#     }), 200

# @app.route('/api/admin/file-access', methods=['GET'])
# @token_required
# @admin_required
# def get_file_access(current_user):
#     accesses = FileAccess.query.order_by(
#         FileAccess.timestamp.desc()
#     ).limit(100).all()
    
#     return jsonify({
#         'accesses': [{
#             'id': a.id,
#             'username': a.username,
#             'file_path': a.file_path,
#             'action': a.action,
#             'risk_level': a.risk_level,
#             'is_authorized': a.is_authorized,
#             'timestamp': a.timestamp.isoformat()
#         } for a in accesses]
#     }), 200

# @app.route('/api/admin/risk-users', methods=['GET'])
# @token_required
# @admin_required
# def get_risk_users(current_user):
#     users = User.query.filter(User.risk_score > 0).order_by(
#         User.risk_score.desc()
#     ).all()
    
#     result = []
#     for user in users:
#         failed_count = LoginAttempt.query.filter_by(
#             user_id=user.id, status='failed'
#         ).count()
        
#         unauthorized_count = FileAccess.query.filter_by(
#             user_id=user.id, is_authorized=False
#         ).count()
        
#         reasons = []
#         if failed_count > 0:
#             reasons.append(f'{failed_count} failed login(s)')
#         if unauthorized_count > 0:
#             reasons.append(f'{unauthorized_count} unauthorized file access(es)')
        
#         status = 'critical' if user.risk_score > 75 else 'high' if user.risk_score > 50 else 'medium'
        
#         result.append({
#             'id': user.id,
#             'username': user.username,
#             'email': user.email,
#             'risk_score': user.risk_score,
#             'status': status,
#             'reasons': ', '.join(reasons),
#             'last_login': user.last_login.isoformat() if user.last_login else None
#         })
    
#     return jsonify({'risk_users': result}), 200

# @app.route('/api/admin/user/<int:user_id>/suspend', methods=['POST'])
# @token_required
# @admin_required
# def suspend_user(current_user, user_id):
#     user = User.query.get(user_id)
#     if not user:
#         return jsonify({'message': 'User not found'}), 404
    
#     user.is_active = False
#     db.session.commit()
    
#     create_notification(
#         user_id,
#         'Account Suspended',
#         'Your account has been suspended by administrator',
#         'danger'
#     )
    
#     return jsonify({'message': f'User {user.username} suspended'}), 200

# # ==================== SOCKET.IO EVENTS ====================

# @socketio.on('connect')
# def handle_connect():
#     print('Client connected')

# @socketio.on('disconnect')
# def handle_disconnect():
#     print('Client disconnected')

# @socketio.on('user_online')
# def handle_user_online(data):
#     token = data.get('token')
#     if not token:
#         return
    
#     try:
#         decoded = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
#         user = User.query.get(decoded['user_id'])
#         if user:
#             user.is_online = True
#             user.last_seen = datetime.utcnow()
#             db.session.commit()
            
#             join_room(f'user_{user.id}')
#             emit('user_status', {
#                 'user_id': user.id,
#                 'status': 'online'
#             }, broadcast=True)
#     except Exception as e:
#         print(f'Error in user_online: {e}')

# @socketio.on('user_offline')
# def handle_user_offline(data):
#     token = data.get('token')
#     if not token:
#         return
    
#     try:
#         decoded = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
#         user = User.query.get(decoded['user_id'])
#         if user:
#             user.is_online = False
#             user.last_seen = datetime.utcnow()
#             db.session.commit()
            
#             leave_room(f'user_{user.id}')
#             emit('user_status', {
#                 'user_id': user.id,
#                 'status': 'offline'
#             }, broadcast=True)
#     except Exception as e:
#         print(f'Error in user_offline: {e}')

# @socketio.on('send_message')
# def handle_send_message(data):
#     try:
#         message = Message(
#             sender_id=data['sender_id'],
#             receiver_id=data.get('receiver_id'),
#             team_id=data.get('team_id'),
#             content=data['content'],
#             message_type=data.get('type', 'text')
#         )
        
#         db.session.add(message)
#         db.session.commit()
        
#         sender = User.query.get(data['sender_id'])
        
#         message_data = {
#             'id': message.id,
#             'sender_id': message.sender_id,
#             'sender_name': sender.full_name if sender else 'Unknown',
#             'sender_username': sender.username if sender else 'unknown',
#             'sender_avatar': sender.avatar_color if sender else '#ccc',
#             'receiver_id': message.receiver_id,
#             'team_id': message.team_id,
#             'content': message.content,
#             'timestamp': message.timestamp.isoformat()
#         }
        
#         if message.receiver_id:
#             emit('new_message', message_data, room=f'user_{message.receiver_id}')
#             create_notification(
#                 message.receiver_id,
#                 f'New message from {sender.full_name}',
#                 message.content[:50],
#                 'message'
#             )
#         elif message.team_id:
#             emit('new_team_message', message_data, room=f'team_{message.team_id}', include_self=True)
        
#     except Exception as e:
#         print(f'Error sending message: {e}')
#         emit('message_error', {'error': str(e)})

# @socketio.on('join_team')
# def handle_join_team(data):
#     join_room(f'team_{data["team_id"]}')
#     emit('joined_team', {'team_id': data['team_id']})

# @socketio.on('leave_team')
# def handle_leave_team(data):
#     leave_room(f'team_{data["team_id"]}')

# @socketio.on('typing')
# def handle_typing(data):
#     if data.get('receiver_id'):
#         emit('user_typing', {
#             'user_id': data['sender_id'],
#             'typing': data['typing']
#         }, room=f'user_{data["receiver_id"]}')

# # ==================== INITIALIZATION ====================

# if __name__ == '__main__':
#     with app.app_context():
#         db.create_all()
        
#         # Create admin user if not exists
#         admin = User.query.filter_by(username='admin').first()
#         if not admin:
#             admin = User(
#                 username='admin',
#                 email='admin@company.com',
#                 password=generate_password_hash('admin123'),
#                 full_name='System Administrator',
#                 department='IT',
#                 role='admin',
#                 avatar_color='#dc3545'
#             )
#             db.session.add(admin)
#             db.session.commit()
#             print('Admin user created: username=admin, password=admin123')
        
#         # Create sample employees
#         sample_users = [
#             {'username': 'john', 'email': 'john@company.com', 'full_name': 'John Doe', 'department': 'Engineering', 'color': '#667eea'},
#             {'username': 'sarah', 'email': 'sarah@company.com', 'full_name': 'Sarah Smith', 'department': 'Marketing', 'color': '#764ba2'},
#             {'username': 'mike', 'email': 'mike@company.com', 'full_name': 'Mike Johnson', 'department': 'Sales', 'color': '#f093fb'},
#         ]
        
#         for user_data in sample_users:
#             if not User.query.filter_by(username=user_data['username']).first():
#                 user = User(
#                     username=user_data['username'],
#                     email=user_data['email'],
#                     password=generate_password_hash('password123'),
#                     full_name=user_data['full_name'],
#                     department=user_data['department'],
#                     role='employee',
#                     avatar_color=user_data['color']
#                 )
#                 db.session.add(user)
        
#         db.session.commit()
#         print('Sample users created')
    
#     socketio.run(app, debug=True, port=5000, allow_unsafe_werkzeug=True)

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO, emit, join_room, leave_room
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from functools import wraps
import requests
from sqlalchemy import event, or_, and_
from sqlalchemy.engine import Engine
import sqlite3
import os


try:
    from ml.anomaly_detector import get_anomaly_score
except Exception:
    get_anomaly_score = None


app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-this-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///enterprise.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    "connect_args": {"check_same_thread": False, "timeout": 30}
}

db = SQLAlchemy(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# SQLite optimizations
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA busy_timeout=30000;")
        cursor.close()

# ==================== MODELS ====================

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(120))
    department = db.Column(db.String(100))
    role = db.Column(db.String(20), default='employee')
    is_active = db.Column(db.Boolean, default=True)
    is_online = db.Column(db.Boolean, default=False)
    last_login = db.Column(db.DateTime)
    last_seen = db.Column(db.DateTime)
    risk_score = db.Column(db.Integer, default=0)
    avatar_color = db.Column(db.String(7), default='#667eea')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class TeamMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey('team.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    role = db.Column(db.String(20), default='member')
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    team_id = db.Column(db.Integer, db.ForeignKey('team.id'), nullable=True)
    content = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='text')
    is_read = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    title = db.Column(db.String(200))
    message = db.Column(db.String(500))
    type = db.Column(db.String(50))
    is_read = db.Column(db.Boolean, default=False)
    link = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class LoginAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    username = db.Column(db.String(80), nullable=False)
    ip_address = db.Column(db.String(50))
    device_info = db.Column(db.String(200))
    location = db.Column(db.String(100))
    status = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_suspicious = db.Column(db.Boolean, default=False)

class FileAccess(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    username = db.Column(db.String(80), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    action = db.Column(db.String(20))
    risk_level = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_authorized = db.Column(db.Boolean, default=True)

class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    activity_type = db.Column(db.String(50))
    description = db.Column(db.String(500))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# ==================== MIDDLEWARE ====================

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        try:
            token = token.split(' ')[1]
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
            if not current_user:
                return jsonify({'message': 'User not found'}), 401
        except Exception as e:
            return jsonify({'message': 'Token is invalid'}), 401
        return f(current_user, *args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(current_user, *args, **kwargs):
        if not current_user or current_user.role != 'admin':
            return jsonify({'message': 'Admin access required'}), 403
        return f(current_user, *args, **kwargs)
    return decorated

# ==================== HELPER FUNCTIONS ====================

def get_location_from_ip(ip):
    try:
        if ip in ['127.0.0.1', 'localhost']:
            return 'Local Network'
        response = requests.get(f'http://ip-api.com/json/{ip}', timeout=3)
        data = response.json()
        return f"{data.get('city', 'Unknown')}, {data.get('country', 'Unknown')}"
    except Exception:
        return 'Unknown'

def detect_suspicious_login(user, ip, device):
    recent_logins = LoginAttempt.query.filter(
        LoginAttempt.user_id == user.id,
        LoginAttempt.status.in_(['success', 'suspicious'])
    ).order_by(LoginAttempt.timestamp.desc()).limit(5).all()

    if not recent_logins:
        return False

    recent_ips = [login.ip_address for login in recent_logins]
    recent_devices = [login.device_info for login in recent_logins]

    if ip not in recent_ips or device not in recent_devices:
        return True
    return False

def calculate_risk_score(user):
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    
    failed_logins = LoginAttempt.query.filter(
        LoginAttempt.user_id == user.id,
        LoginAttempt.status == 'failed',
        LoginAttempt.timestamp > one_hour_ago
    ).count()
    
    unauthorized_access = FileAccess.query.filter(
        FileAccess.user_id == user.id,
        FileAccess.is_authorized == False,
        FileAccess.timestamp > one_hour_ago
    ).count()
    
    suspicious_logins = LoginAttempt.query.filter(
        LoginAttempt.user_id == user.id,
        LoginAttempt.is_suspicious == True,
        LoginAttempt.timestamp > one_hour_ago
    ).count()
    
    risk_score = (failed_logins * 10) + (unauthorized_access * 25) + (suspicious_logins * 15)

    # ===== ML ANOMALY DETECTION (ADDITIVE ONLY) =====
    if get_anomaly_score:
        try:
            _, is_anomaly = get_anomaly_score(user.id)
            if is_anomaly:
                risk_score = min(risk_score + 20, 100)
        except Exception:
            pass
    
    return min(risk_score, 100)

def create_notification(user_id, title, message, notif_type='info', link=None):
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=notif_type,
        link=link
    )
    db.session.add(notification)
    db.session.commit()
    
    # Emit real-time notification
    socketio.emit('new_notification', {
        'id': notification.id,
        'title': notification.title,
        'message': notification.message,
        'type': notification.type,
        'timestamp': notification.timestamp.isoformat()
    }, room=f'user_{user_id}')

# ==================== AUTH ROUTES ====================

@app.route('/')
def home():
    return jsonify({"message": "Enterprise Platform API Running", "status": "ok"})

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json or {}
    
    if not all(k in data for k in ['username', 'email', 'password', 'full_name']):
        return jsonify({'message': 'Missing required fields'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already exists'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already exists'}), 400
    
    hashed_password = generate_password_hash(data['password'])
    new_user = User(
        username=data['username'],
        email=data['email'],
        password=hashed_password,
        full_name=data['full_name'],
        department=data.get('department', 'General'),
        role=data.get('role', 'employee'),
        avatar_color=data.get('avatar_color', '#667eea')
    )
    
    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'message': 'User registered successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Registration failed', 'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json or {}
    ip = request.remote_addr or '127.0.0.1'
    device = request.headers.get('User-Agent', 'Unknown')
    location = get_location_from_ip(ip)
    
    user = User.query.filter_by(username=data.get('username')).first()
    
    if not user or not check_password_hash(user.password, data.get('password', '')):
        attempt = LoginAttempt(
            user_id=user.id if user else None,
            username=data.get('username', ''),
            ip_address=ip,
            device_info=device,
            location=location,
            status='failed'
        )
        db.session.add(attempt)
        db.session.commit()
        
        if user:
            user.risk_score = calculate_risk_score(user)
            db.session.commit()
        
        return jsonify({'message': 'Invalid credentials'}), 401
    
    if not user.is_active:
        return jsonify({'message': 'Account is suspended'}), 403
    
    is_suspicious = detect_suspicious_login(user, ip, device)
    
    attempt = LoginAttempt(
        user_id=user.id,
        username=user.username,
        ip_address=ip,
        device_info=device,
        location=location,
        status='success' if not is_suspicious else 'suspicious',
        is_suspicious=is_suspicious
    )
    db.session.add(attempt)
    
    user.last_login = datetime.utcnow()
    user.last_seen = datetime.utcnow()
    user.is_online = True
    user.risk_score = calculate_risk_score(user)
    db.session.commit()
    
    if is_suspicious:
        create_notification(
            user.id,
            'Suspicious Login Detected',
            f'New login from {location} on {device[:50]}',
            'warning'
        )
    
    token = jwt.encode({
        'user_id': user.id,
        'username': user.username,
        'role': user.role,
        'exp': datetime.utcnow() + timedelta(hours=24)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({
        'token': token,
        'user': {
            'id': user.id,
            'username': user.username,
            'full_name': user.full_name,
            'email': user.email,
            'role': user.role,
            'department': user.department,
            'avatar_color': user.avatar_color,
            'is_suspicious': is_suspicious
        }
    }), 200

# ==================== USER ROUTES ====================

@app.route('/api/users', methods=['GET'])
@token_required
def get_users(current_user):
    users = User.query.filter(User.id != current_user.id).all()
    return jsonify({
        'users': [{
            'id': u.id,
            'username': u.username,
            'full_name': u.full_name,
            'email': u.email,
            'department': u.department,
            'role': u.role,
            'is_online': u.is_online,
            'last_seen': u.last_seen.isoformat() if u.last_seen else None,
            'avatar_color': u.avatar_color
        } for u in users]
    }), 200

@app.route('/api/users/online', methods=['GET'])
@token_required
def get_online_users(current_user):
    users = User.query.filter(User.is_online == True, User.id != current_user.id).all()
    return jsonify({
        'users': [{
            'id': u.id,
            'username': u.username,
            'full_name': u.full_name,
            'department': u.department,
            'avatar_color': u.avatar_color
        } for u in users]
    }), 200

@app.route('/api/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    return jsonify({
        'id': current_user.id,
        'username': current_user.username,
        'full_name': current_user.full_name,
        'email': current_user.email,
        'department': current_user.department,
        'role': current_user.role,
        'avatar_color': current_user.avatar_color,
        'is_online': current_user.is_online,
        'risk_score': current_user.risk_score
    }), 200

# ==================== TEAM ROUTES ====================

@app.route('/api/teams', methods=['GET'])
@token_required
def get_teams(current_user):
    team_members = TeamMember.query.filter_by(user_id=current_user.id).all()
    teams = []
    
    for tm in team_members:
        team = Team.query.get(tm.team_id)
        if team:
            member_count = TeamMember.query.filter_by(team_id=team.id).count()
            teams.append({
                'id': team.id,
                'name': team.name,
                'description': team.description,
                'member_count': member_count,
                'created_at': team.created_at.isoformat()
            })
    
    return jsonify({'teams': teams}), 200

@app.route('/api/teams', methods=['POST'])
@token_required
def create_team(current_user):
    data = request.json or {}
    
    if not data.get('name'):
        return jsonify({'message': 'Team name is required'}), 400
    
    team = Team(
        name=data['name'],
        description=data.get('description', ''),
        created_by=current_user.id
    )
    
    try:
        db.session.add(team)
        db.session.commit()
        
        # Add creator as admin member
        creator_member = TeamMember(
            team_id=team.id,
            user_id=current_user.id,
            role='admin'
        )
        db.session.add(creator_member)
        
        # Add selected members from frontend
        member_ids = data.get('member_ids', [])
        if member_ids and isinstance(member_ids, list):
            for user_id in member_ids:
                # Skip if it's the creator (already added)
                if user_id == current_user.id:
                    continue
                    
                # Verify user exists
                user = User.query.get(user_id)
                if user:
                    team_member = TeamMember(
                        team_id=team.id,
                        user_id=user_id,
                        role='member'
                    )
                    db.session.add(team_member)
                    
                    # Send notification to added member
                    create_notification(
                        user_id,
                        'Added to Team',
                        f'{current_user.full_name} added you to team "{team.name}"',
                        'info'
                    )
        
        db.session.commit()
        
        # Get updated member count
        member_count = TeamMember.query.filter_by(team_id=team.id).count()
        
        return jsonify({
            'message': 'Team created successfully',
            'team': {
                'id': team.id,
                'name': team.name,
                'description': team.description,
                'member_count': member_count
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to create team', 'error': str(e)}), 500

@app.route('/api/teams/<int:team_id>/members', methods=['GET'])
@token_required
def get_team_members(current_user, team_id):
    # Check if user is member of this team
    is_member = TeamMember.query.filter_by(
        team_id=team_id,
        user_id=current_user.id
    ).first()
    
    if not is_member:
        return jsonify({'message': 'You are not a member of this team'}), 403
    
    members = db.session.query(User, TeamMember).join(
        TeamMember, User.id == TeamMember.user_id
    ).filter(TeamMember.team_id == team_id).all()
    
    return jsonify({
        'members': [{
            'id': user.id,
            'username': user.username,
            'full_name': user.full_name,
            'department': user.department,
            'role': member.role,
            'avatar_color': user.avatar_color,
            'is_online': user.is_online,
            'joined_at': member.joined_at.isoformat()
        } for user, member in members]
    }), 200

@app.route('/api/teams/<int:team_id>/add-member', methods=['POST'])
@token_required
def add_team_member(current_user, team_id):
    data = request.json or {}
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'message': 'User ID is required'}), 400
    
    # Check if current user is admin of this team
    admin_member = TeamMember.query.filter_by(
        team_id=team_id,
        user_id=current_user.id,
        role='admin'
    ).first()
    
    if not admin_member:
        return jsonify({'message': 'Only team admins can add members'}), 403
    
    # Check if user already in team
    existing_member = TeamMember.query.filter_by(
        team_id=team_id,
        user_id=user_id
    ).first()
    
    if existing_member:
        return jsonify({'message': 'User is already a member'}), 400
    
    # Verify user exists
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    try:
        team_member = TeamMember(
            team_id=team_id,
            user_id=user_id,
            role='member'
        )
        db.session.add(team_member)
        db.session.commit()
        
        team = Team.query.get(team_id)
        create_notification(
            user_id,
            'Added to Team',
            f'{current_user.full_name} added you to team "{team.name}"',
            'info'
        )
        
        return jsonify({'message': 'Member added successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to add member', 'error': str(e)}), 500

@app.route('/api/teams/<int:team_id>/remove-member', methods=['POST'])
@token_required
def remove_team_member(current_user, team_id):
    data = request.json or {}
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'message': 'User ID is required'}), 400
    
    # Check if current user is admin of this team
    admin_member = TeamMember.query.filter_by(
        team_id=team_id,
        user_id=current_user.id,
        role='admin'
    ).first()
    
    if not admin_member:
        return jsonify({'message': 'Only team admins can remove members'}), 403
    
    member = TeamMember.query.filter_by(
        team_id=team_id,
        user_id=user_id
    ).first()
    
    if not member:
        return jsonify({'message': 'Member not found'}), 404
    
    # Prevent removing the last admin
    if member.role == 'admin':
        admin_count = TeamMember.query.filter_by(
            team_id=team_id,
            role='admin'
        ).count()
        if admin_count <= 1:
            return jsonify({'message': 'Cannot remove the last admin'}), 400
    
    try:
        db.session.delete(member)
        db.session.commit()
        
        team = Team.query.get(team_id)
        create_notification(
            user_id,
            'Removed from Team',
            f'You were removed from team "{team.name}"',
            'warning'
        )
        
        return jsonify({'message': 'Member removed successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to remove member', 'error': str(e)}), 500

# ==================== MESSAGE ROUTES ====================

@app.route('/api/messages/direct/<int:user_id>', methods=['GET'])
@token_required
def get_direct_messages(current_user, user_id):
    messages = Message.query.filter(
        or_(
            and_(Message.sender_id == current_user.id, Message.receiver_id == user_id),
            and_(Message.sender_id == user_id, Message.receiver_id == current_user.id)
        )
    ).order_by(Message.timestamp.asc()).all()
    
    # Mark messages as read
    Message.query.filter(
        Message.sender_id == user_id,
        Message.receiver_id == current_user.id,
        Message.is_read == False
    ).update({'is_read': True})
    db.session.commit()
    
    return jsonify({
        'messages': [{
            'id': m.id,
            'sender_id': m.sender_id,
            'content': m.content,
            'is_read': m.is_read,
            'timestamp': m.timestamp.isoformat()
        } for m in messages]
    }), 200

@app.route('/api/messages/team/<int:team_id>', methods=['GET'])
@token_required
def get_team_messages(current_user, team_id):
    # Check if user is member of this team
    is_member = TeamMember.query.filter_by(
        team_id=team_id,
        user_id=current_user.id
    ).first()
    
    if not is_member:
        return jsonify({'message': 'You are not a member of this team'}), 403
    
    messages = Message.query.filter_by(team_id=team_id).order_by(
        Message.timestamp.asc()
    ).all()
    
    result = []
    for m in messages:
        sender = User.query.get(m.sender_id)
        result.append({
            'id': m.id,
            'sender_id': m.sender_id,
            'sender_name': sender.full_name if sender else 'Unknown',
            'sender_username': sender.username if sender else 'unknown',
            'sender_avatar': sender.avatar_color if sender else '#ccc',
            'content': m.content,
            'timestamp': m.timestamp.isoformat()
        })
    
    return jsonify({'messages': result}), 200

@app.route('/api/messages/conversations', methods=['GET'])
@token_required
def get_conversations(current_user):
    # Get all users current user has messaged with
    sent = db.session.query(Message.receiver_id).filter(
        Message.sender_id == current_user.id,
        Message.receiver_id.isnot(None)
    ).distinct()
    
    received = db.session.query(Message.sender_id).filter(
        Message.receiver_id == current_user.id
    ).distinct()
    
    user_ids = set([r[0] for r in sent] + [r[0] for r in received])
    
    conversations = []
    for user_id in user_ids:
        user = User.query.get(user_id)
        if not user:
            continue
        
        last_message = Message.query.filter(
            or_(
                and_(Message.sender_id == current_user.id, Message.receiver_id == user_id),
                and_(Message.sender_id == user_id, Message.receiver_id == current_user.id)
            )
        ).order_by(Message.timestamp.desc()).first()
        
        unread_count = Message.query.filter(
            Message.sender_id == user_id,
            Message.receiver_id == current_user.id,
            Message.is_read == False
        ).count()
        
        conversations.append({
            'user': {
                'id': user.id,
                'username': user.username,
                'full_name': user.full_name,
                'avatar_color': user.avatar_color,
                'is_online': user.is_online
            },
            'last_message': {
                'content': last_message.content if last_message else '',
                'timestamp': last_message.timestamp.isoformat() if last_message else None
            },
            'unread_count': unread_count
        })
    
    conversations.sort(key=lambda x: x['last_message']['timestamp'] or '', reverse=True)
    
    return jsonify({'conversations': conversations}), 200

# ==================== NOTIFICATION ROUTES ====================

@app.route('/api/notifications', methods=['GET'])
@token_required
def get_notifications(current_user):
    notifications = Notification.query.filter_by(
        user_id=current_user.id
    ).order_by(Notification.timestamp.desc()).limit(50).all()
    
    return jsonify({
        'notifications': [{
            'id': n.id,
            'title': n.title,
            'message': n.message,
            'type': n.type,
            'is_read': n.is_read,
            'link': n.link,
            'timestamp': n.timestamp.isoformat()
        } for n in notifications]
    }), 200

@app.route('/api/notifications/<int:notif_id>/read', methods=['POST'])
@token_required
def mark_notification_read(current_user, notif_id):
    notification = Notification.query.get(notif_id)
    if notification and notification.user_id == current_user.id:
        notification.is_read = True
        db.session.commit()
        return jsonify({'message': 'Notification marked as read'}), 200
    return jsonify({'message': 'Notification not found'}), 404

# ==================== FILE ACCESS ROUTES ====================

@app.route('/api/file-access', methods=['POST'])
@token_required
def file_access(current_user):
    data = request.json or {}
    file_path = data.get('file_path', '')
    
    restricted_files = [
        '/confidential/', '/admin/', '/hr/salary',
        '/credentials', '/passwords'
    ]
    
    is_authorized = True
    risk_level = 'low'
    
    for restricted in restricted_files:
        if restricted in file_path:
            if current_user.role != 'admin':
                is_authorized = False
                risk_level = 'critical' if '/admin/' in file_path else 'high'
            break
    
    access = FileAccess(
        user_id=current_user.id,
        username=current_user.username,
        file_path=file_path,
        action='allowed' if is_authorized else 'denied',
        risk_level=risk_level,
        is_authorized=is_authorized
    )
    db.session.add(access)
    
    if not is_authorized:
        current_user.risk_score = calculate_risk_score(current_user)
        create_notification(
            current_user.id,
            'Unauthorized Access Attempt',
            f'Access denied to {file_path}',
            'danger'
        )
    
    db.session.commit()
    
    return jsonify({
        'allowed': is_authorized,
        'risk_level': risk_level,
        'message': 'Access granted' if is_authorized else 'Access denied'
    }), 200 if is_authorized else 403

# ==================== ADMIN ROUTES ====================

@app.route('/api/admin/dashboard', methods=['GET'])
@token_required
@admin_required
def admin_dashboard(current_user):
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    online_users = User.query.filter_by(is_online=True).count()
    
    today = datetime.utcnow().date()
    today_logins = LoginAttempt.query.filter(
        db.func.date(LoginAttempt.timestamp) == today
    ).count()
    
    failed_logins = LoginAttempt.query.filter(
        LoginAttempt.status == 'failed',
        db.func.date(LoginAttempt.timestamp) == today
    ).count()
    
    blocked_files = FileAccess.query.filter(
        FileAccess.is_authorized == False,
        db.func.date(FileAccess.timestamp) == today
    ).count()
    
    risk_users = User.query.filter(User.risk_score > 50).count()
    
    return jsonify({
        'stats': {
            'total_users': total_users,
            'active_users': active_users,
            'online_users': online_users,
            'today_logins': today_logins,
            'failed_logins': failed_logins,
            'blocked_files': blocked_files,
            'risk_users': risk_users
        }
    }), 200

@app.route('/api/admin/login-attempts', methods=['GET'])
@token_required
@admin_required
def get_login_attempts(current_user):
    attempts = LoginAttempt.query.order_by(
        LoginAttempt.timestamp.desc()
    ).limit(100).all()
    
    return jsonify({
        'attempts': [{
            'id': a.id,
            'username': a.username,
            'ip_address': a.ip_address,
            'device_info': a.device_info,
            'location': a.location,
            'status': a.status,
            'is_suspicious': a.is_suspicious,
            'timestamp': a.timestamp.isoformat()
        } for a in attempts]
    }), 200

@app.route('/api/admin/file-access', methods=['GET'])
@token_required
@admin_required
def get_file_access(current_user):
    accesses = FileAccess.query.order_by(
        FileAccess.timestamp.desc()
    ).limit(100).all()
    
    return jsonify({
        'accesses': [{
            'id': a.id,
            'username': a.username,
            'file_path': a.file_path,
            'action': a.action,
            'risk_level': a.risk_level,
            'is_authorized': a.is_authorized,
            'timestamp': a.timestamp.isoformat()
        } for a in accesses]
    }), 200

@app.route('/api/admin/risk-users', methods=['GET'])
@token_required
@admin_required
def get_risk_users(current_user):
    users = User.query.filter(User.risk_score > 0).order_by(
        User.risk_score.desc()
    ).all()
    
    result = []
    for user in users:
        failed_count = LoginAttempt.query.filter_by(
            user_id=user.id, status='failed'
        ).count()
        
        unauthorized_count = FileAccess.query.filter_by(
            user_id=user.id, is_authorized=False
        ).count()
        
        reasons = []
        if failed_count > 0:
            reasons.append(f'{failed_count} failed login(s)')
        if unauthorized_count > 0:
            reasons.append(f'{unauthorized_count} unauthorized file access(es)')
        
        status = 'critical' if user.risk_score > 75 else 'high' if user.risk_score > 50 else 'medium'
        
        result.append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'risk_score': user.risk_score,
            'status': status,
            'reasons': ', '.join(reasons),
            'last_login': user.last_login.isoformat() if user.last_login else None
        })
    
    return jsonify({'risk_users': result}), 200

@app.route('/api/admin/user/<int:user_id>/suspend', methods=['POST'])
@token_required
@admin_required
def suspend_user(current_user, user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    user.is_active = False
    db.session.commit()
    
    create_notification(
        user_id,
        'Account Suspended',
        'Your account has been suspended by administrator',
        'danger'
    )
    
    return jsonify({'message': f'User {user.username} suspended'}), 200

# ==================== SOCKET.IO EVENTS ====================

@socketio.on('connect')
def handle_connect():
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('user_online')
def handle_user_online(data):
    token = data.get('token')
    if not token:
        return
    
    try:
        decoded = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        user = User.query.get(decoded['user_id'])
        if user:
            user.is_online = True
            user.last_seen = datetime.utcnow()
            db.session.commit()
            
            join_room(f'user_{user.id}')
            emit('user_status', {
                'user_id': user.id,
                'status': 'online'
            }, broadcast=True)
    except Exception as e:
        print(f'Error in user_online: {e}')

@socketio.on('user_offline')
def handle_user_offline(data):
    token = data.get('token')
    if not token:
        return
    
    try:
        decoded = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        user = User.query.get(decoded['user_id'])
        if user:
            user.is_online = False
            user.last_seen = datetime.utcnow()
            db.session.commit()
            
            leave_room(f'user_{user.id}')
            emit('user_status', {
                'user_id': user.id,
                'status': 'offline'
            }, broadcast=True)
    except Exception as e:
        print(f'Error in user_offline: {e}')

@socketio.on('send_message')
def handle_send_message(data):
    try:
        message = Message(
            sender_id=data['sender_id'],
            receiver_id=data.get('receiver_id'),
            team_id=data.get('team_id'),
            content=data['content'],
            message_type=data.get('type', 'text')
        )
        
        db.session.add(message)
        db.session.commit()
        
        sender = User.query.get(data['sender_id'])
        
        message_data = {
            'id': message.id,
            'sender_id': message.sender_id,
            'sender_name': sender.full_name if sender else 'Unknown',
            'sender_username': sender.username if sender else 'unknown',
            'sender_avatar': sender.avatar_color if sender else '#ccc',
            'receiver_id': message.receiver_id,
            'team_id': message.team_id,
            'content': message.content,
            'timestamp': message.timestamp.isoformat()
        }
        
        if message.receiver_id:
            emit('new_message', message_data, room=f'user_{message.receiver_id}')
            create_notification(
                message.receiver_id,
                f'New message from {sender.full_name}',
                message.content[:50],
                'message'
            )
        elif message.team_id:
            emit('new_team_message', message_data, room=f'team_{message.team_id}', include_self=True)
        
    except Exception as e:
        print(f'Error sending message: {e}')
        emit('message_error', {'error': str(e)})

@socketio.on('join_team')
def handle_join_team(data):
    join_room(f'team_{data["team_id"]}')
    emit('joined_team', {'team_id': data['team_id']})

@socketio.on('leave_team')
def handle_leave_team(data):
    leave_room(f'team_{data["team_id"]}')

@socketio.on('typing')
def handle_typing(data):
    if data.get('receiver_id'):
        emit('user_typing', {
            'user_id': data['sender_id'],
            'typing': data['typing']
        }, room=f'user_{data["receiver_id"]}')

# ==================== INITIALIZATION ====================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create admin user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@company.com',
                password=generate_password_hash('admin123'),
                full_name='System Administrator',
                department='IT',
                role='admin',
                avatar_color='#dc3545'
            )
            db.session.add(admin)
            db.session.commit()
            print('Admin user created: username=admin, password=admin123')
        
        # Create sample employees
        sample_users = [
            {'username': 'john', 'email': 'john@company.com', 'full_name': 'John Doe', 'department': 'Engineering', 'color': '#667eea'},
            {'username': 'sarah', 'email': 'sarah@company.com', 'full_name': 'Sarah Smith', 'department': 'Marketing', 'color': '#764ba2'},
            {'username': 'mike', 'email': 'mike@company.com', 'full_name': 'Mike Johnson', 'department': 'Sales', 'color': '#f093fb'},
        ]
        
        for user_data in sample_users:
            if not User.query.filter_by(username=user_data['username']).first():
                user = User(
                    username=user_data['username'],
                    email=user_data['email'],
                    password=generate_password_hash('password123'),
                    full_name=user_data['full_name'],
                    department=user_data['department'],
                    role='employee',
                    avatar_color=user_data['color']
                )
                db.session.add(user)
        
        db.session.commit()
        print('Sample users created')
    
    socketio.run(app, debug=True, port=5000, allow_unsafe_werkzeug=True)