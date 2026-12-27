
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
import os

db = SQLAlchemy()


def create_app():
    app = Flask(__name__, instance_relative_config=True)

    # Charger la configuration
    app.config.from_object("config.Config")

    # Créer le dossier instance
    os.makedirs(app.instance_path, exist_ok=True)

    # Initialiser la base de données
    db.init_app(app)

    # Enregistrer les routes API
    from app.routes import api
    app.register_blueprint(api)

    # Enregistrer les routes de synchronisation du modèle
    from app.model_routes import model_api
    app.register_blueprint(model_api)

    # Route d'accueil
    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "message": "Bienvenue sur WildTrack AI",
            "status": "API en fonctionnement"
        })

    return app
