
from datetime import timedelta

from app import db
from app.models import (
    WildlifeDetection,
    SensorMeasurement,
    Alert
)


# Fenêtre temporelle maximale pour associer les données
FUSION_WINDOW_MINUTES = 5


def calculate_risk(detection, measurement):
    """
    Calcule un niveau de risque à partir de YOLO
    et des mesures des capteurs.

    Ces seuils sont des règles heuristiques de démonstration.
    """

    confidence = detection.confidence
    motion = measurement.motion_detected
    distance = measurement.distance_cm

    # Risque élevé
    if confidence >= 0.70 and motion and distance <= 100:
        return "high"

    # Risque moyen
    if confidence >= 0.50 and (motion or distance <= 150):
        return "medium"

    # Risque faible
    return "low"


def fuse_detection(detection_id):
    """
    Associe une détection YOLO à la mesure de capteur
    temporellement la plus proche, pour la même station.
    """

    detection = db.session.get(WildlifeDetection, detection_id)

    if detection is None:
        return {
            "success": False,
            "message": "Détection introuvable."
        }

    window = timedelta(minutes=FUSION_WINDOW_MINUTES)

    start_time = detection.timestamp - window
    end_time = detection.timestamp + window

    measurements = SensorMeasurement.query.filter(
        SensorMeasurement.station_id == detection.station_id,
        SensorMeasurement.timestamp >= start_time,
        SensorMeasurement.timestamp <= end_time
    ).all()

    if not measurements:
        return {
            "success": False,
            "message": "Aucune mesure compatible dans la fenêtre de 5 minutes."
        }

    # Sélection de la mesure temporellement la plus proche
    measurement = min(
        measurements,
        key=lambda item: abs(
            (item.timestamp - detection.timestamp).total_seconds()
        )
    )

    risk_level = calculate_risk(detection, measurement)

    # Mise à jour du niveau de risque de la détection
    detection.risk_level = risk_level

    # Création d'une alerte uniquement si le risque est élevé
    if risk_level == "high":

        alert_type = "Wildlife detection"

        # Éviter de créer deux fois la même alerte
        existing_alert = Alert.query.filter(
            Alert.station_id == detection.station_id,
            Alert.alert_type == alert_type,
            Alert.timestamp >= start_time,
            Alert.timestamp <= end_time
        ).first()

        if existing_alert is None:
            alert = Alert(
                station_id=detection.station_id,
                alert_type=alert_type,
                risk_level=risk_level,
                message=(
                    f"{detection.animal_class} détecté près de la route. "
                    "Risque élevé de collision."
                ),
                timestamp=detection.timestamp
            )
            db.session.add(alert)

    db.session.commit()

    return {
        "success": True,
        "detection_id": detection.id,
        "animal": detection.animal_class,
        "confidence": detection.confidence,
        "measurement_id": measurement.id,
        "motion_detected": measurement.motion_detected,
        "distance_cm": measurement.distance_cm,
        "light_level": measurement.light_level,
        "risk_level": risk_level
    }
