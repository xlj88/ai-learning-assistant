from flask import Flask
from flask_cors import CORS
from app.api import blueprint
import os

app = Flask(__name__)
app.config['DEBUG'] = True
CORS(app, resources={"/*": {"origins": "*"}})

app.register_blueprint(blueprint, url_prefix="/api")

@app.route("/")
def read_root():
    return {"message": "AI学习助手API服务"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True, use_reloader=False)
