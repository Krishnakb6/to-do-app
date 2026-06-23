from flask import Flask, jsonify,request
from model import User,db,Userl
from flask_jwt_extended import JWTManager
from auth import auth_bp
from flask import abort
from flask_jwt_extended import jwt_required,get_jwt_identity
from dotenv import load_dotenv
from werkzeug.exceptions import HTTPException
import logging
import os

load_dotenv()

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("SQLALCHEMY_DATABASE_URI")
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")

db.init_app(app)

jwt = JWTManager(app)

app.register_blueprint(auth_bp)


@app.route('/tasks',methods=['POST'])
@jwt_required()
def tasks_post():
    data = request.get_json(silent=True)
    if not data:
        abort(400, description="No JSON provided")
    if 'task' not in data:
        abort(400, description="task required")
    if 'status' not in data:
        abort(400, description="status required")
    if data['task'].strip() == "" or data['status'].strip() == "":
        abort(400, description="task cannot be empty")
    existing = User.query.filter_by(task=data['task']).first()
    if existing:
        abort(400, description="Task already exists")
    user_id=get_jwt_identity()
    user=Userl.query.get(user_id)
    
    new_user=User(task=data['task'],status=data['status'],user_id=user.id)
    db.session.add(new_user)
    db.session.commit()
    return jsonify(new_user.to_dict()), 201

@app.route('/tasks/<string:task_id>', methods=['GET'])
@jwt_required()
def tasks_get(task_id):
    task1 = User.query.get(task_id)
    if not task1:
        return jsonify({"error": "Task not found"}), 404
    user_id = get_jwt_identity()
    user = Userl.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 401
    if user.role != "admin" and task1.user_id != user.id:
        return jsonify({"error": "No access"}), 403
    return jsonify(task1.to_dict()), 200

@app.route('/tasks', methods=['GET'])
@jwt_required()
def tasks_get_admin():
    user_id = get_jwt_identity()
    user = Userl.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 401
    if user.role != "admin":
        abort(403, description="Admin Only")
    tasks = User.query.all()
    return jsonify([t.to_dict() for t in tasks]), 200

@app.route('/tasks/<string:task>', methods=['PUT'])
@jwt_required()
def status_update(task):
    data = request.get_json(silent=True)
    if not data:
        abort(400, description="No JSON provided")
    if 'task' not in data or 'status' not in data:
        abort(400, description="Missing fields")
    if data['task'].strip() == "" or data['status'].strip() == "":
        abort(400, description="task cannot be empty")
    task1 = User.query.filter_by(task=task).first()
    if not task1:
        return jsonify({"error": "Task not found"}), 404
    user_id = get_jwt_identity()
    user = Userl.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 401
    if user.role != "admin" and task1.user_id != user.id:
        return jsonify({"error": "No access"}), 403
    task1.task = data['task']
    task1.status = data['status']
    db.session.commit()
    return jsonify(task1.to_dict()), 200


@app.route('/tasks/<string:task>', methods=['DELETE'])
@jwt_required()
def tasks_delete(task):
    task1 = User.query.filter_by(task=task).first()
    if not task1:
        return jsonify({"error": "Task not found"}), 404
    user_id = get_jwt_identity()
    user = Userl.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 401
    if user.role != "admin" and task1.user_id != user.id:
        abort(403, description="No access")
    db.session.delete(task1)
    db.session.commit()
    return jsonify({"message": "Deleted"}), 200


#logging.basicConfig(level=logging.INFO)
#logger = logging.getLogger(__name__)


@app.errorhandler(HTTPException)
def handle_http_exception(e):
    return jsonify({
        "error": e.name,
        "message": e.description
    }), e.code



if __name__=="__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True,port=5010)