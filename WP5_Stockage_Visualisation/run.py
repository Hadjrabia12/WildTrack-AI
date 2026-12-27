from app import create_app

# Création de l'application
app = create_app()

# Démarrage du serveur Flask
if __name__ == "__main__":
    app.run(debug=True)