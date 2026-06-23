from flask import Blueprint, request, jsonify
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token
from flask import abort

from model import Userl, db

auth_bp = Blueprint("auth", __name__)

bcrypt = Bcrypt()


@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json()
    if not data or "username" not in data or "password" not in data:
        abort(400, description="Missing username or password")
    if Userl.query.filter_by(username=data["username"]).first():
        abort(400, description="User already exists")

    hashed = bcrypt.generate_password_hash(data["password"]).decode("utf-8")

    user = Userl(username=data["username"],password=hashed,role=data.get("role","user"))

    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User registered"})


@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json()
    if not data or "username" not in data or "password" not in data:
        abort(400, description="Missing username or password")

    user = Userl.query.filter_by(username=data["username"]).first()

    if not user:
        abort(401, description="Invalid username")

    if not bcrypt.check_password_hash(user.password,data["password"]):
        abort(401, description="Invalid password")
    
    token = create_access_token(identity=str(user.id))

    return jsonify(access_token=token)