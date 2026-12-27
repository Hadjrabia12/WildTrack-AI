
import json
import getpass
import ssl
import os

from datetime import datetime, timezone

import paho.mqtt.client as mqtt

from app import db
from app.models import Station, WildlifeDetection
from app.services.fusion_service import fuse_detection


# Configuration MQTT TLS
MQTT_BROKER = "100.94.57.99"
MQTT_PORT = 8883
MQTT_TOPIC = "wildtrack/station01/detection"

CA_CERT = os.getenv(
    "MQTT_CA_CERT",
    r"C:\Users\megha\wildtrack-mqtt\config\certs\ca.crt"
)

MQTT_USERNAME = os.getenv("MQTT_USERNAME", "wildtrack_user")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

# Correspondance entre station MQTT et SQLite
STATION_MAPPING = {
    "station01": 1
}


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connexion MQTT TLS YOLO réussie !")
        client.subscribe(MQTT_TOPIC, qos=1)
        print("Abonnement YOLO :", MQTT_TOPIC)
    else:
        print("Échec de connexion MQTT :", reason_code)


def on_message(client, app, msg):
    try:
        data = json.loads(msg.payload.decode("utf-8"))

        # Vérification des champs obligatoires
        required_fields = [
            "station_id",
            "model",
            "timestamp",
            "source_image",
            "detection_count",
            "detections"
        ]

        for field in required_fields:
            if field not in data:
                raise ValueError(f"Champ manquant : {field}")

        station_id = STATION_MAPPING.get(data["station_id"])

        if station_id is None:
            raise ValueError("Identifiant de station inconnu")

        if not isinstance(data["detections"], list):
            raise ValueError("Le champ detections doit être une liste")

        if data["detection_count"] != len(data["detections"]):
            raise ValueError("Nombre de détections incohérent")

        # Conversion de l'horodatage en UTC
        detection_time = datetime.fromisoformat(
            data["timestamp"].replace("Z", "+00:00")
        )

        if detection_time.tzinfo is not None:
            detection_time = detection_time.astimezone(
                timezone.utc
            ).replace(tzinfo=None)

        with app.app_context():

            station = db.session.get(Station, station_id)

            if station is None:
                raise ValueError("Station absente de SQLite")

            saved_records = []

            # Enregistrement de chaque détection
            for detection in data["detections"]:

                animal_class = detection["class"]
                confidence = float(detection["confidence"])
                bbox = detection["bbox"]

                if not isinstance(bbox, dict):
                    raise ValueError("Bounding box invalide")

                if not 0 <= confidence <= 1:
                    raise ValueError("Confiance invalide")

                for key in ("x", "y", "width", "height"):
                    if key not in bbox:
                        raise ValueError(
                            f"Coordonnée manquante : {key}"
                        )

                record = WildlifeDetection(
                    station_id=station_id,
                    animal_class=animal_class,
                    confidence=confidence,
                    model_name=data["model"],
                    source_image=data["source_image"],
                    bbox=json.dumps(bbox),
                    risk_level="pending",
                    timestamp=detection_time
                )

                db.session.add(record)
                saved_records.append(record)

            # Sauvegarde avant la fusion
            db.session.commit()

            print("Message YOLO traité avec succès !")
            print("Station :", data["station_id"])
            print("Modèle :", data["model"])
            print("Détections enregistrées :", len(saved_records))

            # Fusion automatique de chaque détection
            print("\n--- FUSION AUTOMATIQUE FOG ---")

            for record in saved_records:
                try:
                    result = fuse_detection(record.id)
                    print("Résultat fusion :", result)

                except Exception as error:
                    print(
                        f"Erreur de fusion pour la détection "
                        f"{record.id} : {error}"
                    )

    except (
        json.JSONDecodeError,
        UnicodeDecodeError,
        ValueError,
        KeyError
    ) as error:

        with app.app_context():
            db.session.rollback()

        print("Message YOLO invalide :", error)

    except Exception as error:

        with app.app_context():
            db.session.rollback()

        print("Erreur traitement YOLO :", error)


def start_yolo_mqtt(app):

    password = getpass.getpass("Mot de passe MQTT YOLO : ")

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2
    )

    client.user_data_set(app)

    client.username_pw_set(
        MQTT_USERNAME,
        password
    )

    client.tls_set(
        ca_certs=CA_CERT,
        cert_reqs=ssl.CERT_REQUIRED,
        tls_version=ssl.PROTOCOL_TLS_CLIENT
    )

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_start()

    return client
