from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_cors import CORS


app = Flask(__name__)
CORS(app, origins = ["http://localhost:5137"])

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///todo.db"
db = SQLAlchemy(app)

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String, nullable=False)
    description = db.Column(db.String, nullable=False)
    category = db.Column(db.String, nullable=False)
    completed = db.Column(db.Boolean, default=False)
    createdAt = db.Column(db.DateTime, default= datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "text": self.text,
            "description": self.description,
            "category": self.category,
            "completed": self.completed,
            "createdAt": self.createdAt.isoformat()
        }
    
def get_todos():
    todos = Todo.query.all()
    return {
        "response": [todo.to_dict() for todo in todos]
        }, 200


def add_todo():
    data = request.get_json()

    if not data:
        return {
            "message": "No data provided"
            }, 400

    text = data.get("text")
    description = data.get("description")
    category = data.get("category")
    completed = data.get("completed", False)

    if not text or not description or not category:
        return {
            "message": "Text, description and category are all required"
            }, 400

    new_todo = Todo(text=text, description=description, category=category, completed=completed)
    db.session.add(new_todo)
    db.session.commit()

    return {
        "response": new_todo.to_dict(),
        "message": "Todo successfully added"
    }, 201


def delete_todo(id):
    todo = db.session.get(Todo, id)    
    if not todo:
        return {
            "message":"no todos found with the given ID"
            }, 404
    else:
        db.session.delete(todo)
        db.session.commit()
        return {
            "message":"todo succesfully deleted"
            }, 200
   
  
def update_todo(id):    
    todo = db.session.get(Todo, id)

    if not todo:
        return {
            "message": "Todo with the given ID does not exist"
            }, 404

    data = request.get_json()

    if not data:
        return {
            "message": "No data provided"
            }, 400

    if "text" in data:
        todo.text = data["text"]

    if "description" in data:
        todo.description = data["description"]

    if "category" in data:
        todo.category = data["category"]

    if "completed" in data:
        todo.completed = data["completed"]

    db.session.commit()

    return {
        "message": "Todo updated successfully",
        "todo": todo.to_dict()
    }, 200


@app.route("/")
def home():
    return "Todo Server with Flask is running"


@app.route("/todos", methods=['POST', 'GET'])
def add_or_remove():
    if request.method == "POST":
      return add_todo()
    elif request.method == "GET":
        return get_todos()

@app.route("/todos/<int:id>", methods = ['DELETE', 'PUT'])
def update_or_delete(id):
    if request.method == "DELETE":
        return delete_todo(id)
    elif request.method == "PUT":
        return update_todo(id)
    

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)