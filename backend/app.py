from flask import Flask, jsonify
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from database import mongo
from routes.auth_routes import auth_bp
from routes.farmer_routes import farmer_bp
from routes.buyer_routes import buyer_bp
from config import DEBUG, SECRET_KEY,MONGO_URI


def create_app():
    app = Flask(__name__)
    
    # Config
    # app.config["SECRET_KEY"] = SECRET_KEY
    # app.config["DEBUG"] = DEBUG
    # app.config["MONGO_URI"] = MONGO_URI
    app.config.from_object("config.Config   ")

    # Enable CORS
    CORS(app)

    # Initialize extensions
    mongo.init_app(app)
    bcrypt = Bcrypt(app)

    # Register Blueprints
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(farmer_bp, url_prefix="/api/farmers")
    app.register_blueprint(buyer_bp, url_prefix="/api/buyers")

    # Simple home route
    @app.route('/')
    def home():
        return jsonify({"message": "Farm2Home API running 🌱"})

    return app, bcrypt


if __name__ == "__main__":
    app, bcrypt = create_app()
    # app.run(debug=True)    
    app.run(host="0.0.0.0", port=5000)

