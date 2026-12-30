
import json
import os
from datetime import timedelta

import paho.mqtt.client as mqtt

from app import db
from app.models import SensorMeasurement, Station, WildlifeDetection
from app.services.fusion_service import fuse_detection


# Configuration du broker MQTT
MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = 1883
MQTT_TOPIC = "wildtrack/station01/sensors"

# Fenetre de recherche des detections en attente
FUSION_WINDOW_MINUTES = 5


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connexion au broker MQTT reussie")
        client.subscribe(MQTT_TOPIC)
        print(f"Abonne au topic : {MQTT_TOPIC}")
    else:
        print(f"Echec de connexion MQTT : {reason_code}")


def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode("utf-8"))

        required_fields = [
            "station_id",
            "motion_detected",
            "light_level",
            "distance_cm"
        ]

        for field in required_fields:
            if field not in data:
                print(f"Champ manquant : {field}")
                return

        with userdata.app_context():
            station = db.session.get(Station, data["station_id"])

            if station is None:
                print("Station inconnue :", data["station_id"])
                return

            measurement = SensorMeasurement(
                station_id=data["station_id"],
                motion_detected=data["motion_detected"],
                light_level=data["light_level"],
                distance_cm=data["distance_cm"]
            )

            db.session.add(measurement)
            db.session.commit()

            print("Mesure MQTT enregistree :", measurement.id)

            # Rechercher les detections en attente
            # dans la fenetre de +/- 5 minutes.
            window = timedelta(minutes=FUSION_WINDOW_MINUTES)

            start_time = measurement.timestamp - window
            end_time = measurement.timestamp + window

            pending_detections = WildlifeDetection.query.filter(
                WildlifeDetection.station_id == measurement.station_id,
                WildlifeDetection.risk_level == "pending",
                WildlifeDetection.timestamp >= start_time,
                WildlifeDetection.timestamp <= end_time
            ).all()

            for detection in pending_detections:
                print(
                    f"Nouvelle tentative de fusion pour "
                    f"la detection {detection.id}"
                )

                result = fuse_detection(detection.id)
                print("Resultat fusion automatique :", result)

    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Message MQTT JSON invalide")

    except Exception as error:
        db.session.rollback()
        print("Erreur lors du traitement MQTT :", error)


def start_mqtt(app):
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2
    )

    client.user_data_set(app)

    client.username_pw_set(
        os.getenv("MQTT_USERNAME"),
        os.getenv("MQTT_PASSWORD")
    )

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_start()

    return client
