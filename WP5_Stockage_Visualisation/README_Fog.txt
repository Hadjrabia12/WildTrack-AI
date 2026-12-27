WILDTRACK AI - APPLICATION FOG
================================

1. PREREQUIS
- Python 3.11
- Un broker MQTT accessible
- Le certificat CA du broker pour la connexion YOLO TLS
- Tailscale si le broker est accessible via le reseau Tailscale

2. INSTALLATION

Creer un environnement virtuel :
python -m venv venv

Activer l'environnement :
.\venv\Scripts\Activate.ps1

Installer les dependances :
pip install -r requirements.txt

3. INITIALISATION DE LA BASE DE DONNEES

Executer :
python init_db.py

Cette commande cree les tables SQLite et la station WildTrack_Station_01 si necessaire.

4. LANCEMENT DE FLASK

python run.py

API :
http://127.0.0.1:5000

5. RECEPTION DES MESURES MQTT

Dans un autre terminal :

$env:MQTT_USERNAME="wildtrack_user"
$env:MQTT_PASSWORD="VOTRE_MOT_DE_PASSE"

Puis :
python run_mqtt.py

Le broker et le port doivent correspondre a la configuration MQTT du fichier mqtt_client.py.

6. RECEPTION DES DETECTIONS YOLO

Dans un autre terminal :

$env:MQTT_CA_CERT="CHEMIN_COMPLET_VERS_ca.crt"

Puis :
python run_yolo_mqtt.py

Le programme demande le mot de passe MQTT.

Le certificat CA doit etre fourni separement et le broker doit etre accessible.

7. LANCEMENT DU DASHBOARD

streamlit run dashboard/dashboard.py

8. FUSION FOG

Le module fusion_service.py associe automatiquement les detections YOLO aux mesures des capteurs dans une fenetre temporelle de cinq minutes.

Il calcule un niveau de risque LOW, MEDIUM ou HIGH selon les regles heuristiques definies dans le projet.

Une alerte est creee lorsqu'un risque HIGH est detecte.

REMARQUE :
Les regles de calcul du risque sont experimentales et doivent etre validees avec des donnees reelles.

SECURITE :
Ne jamais partager les mots de passe MQTT dans cette archive.
Le certificat CA doit etre transmis separement par un canal securise.
Adapter les adresses du broker et les parametres reseau a l'environnement de chaque machine.
