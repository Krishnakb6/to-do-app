from flask_sqlalchemy import SQLAlchemy

db=SQLAlchemy()

class Userl(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role=db.Column(db.String(20),nullable=False,default="user")
    tasks=db.relationship("User",backref="owner",lazy=True)


class User(db.Model):
    __tablename__ = "tasks"
    
    id = db.Column(db.Integer, primary_key=True)
    task=db.Column(db.String(100))
    status=db.Column(db.String(100))
    user_id=db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)


    def to_dict(self):
        return {"id":self.id,"task": self.task,"status":self.status,"owner":self.owner.username}

