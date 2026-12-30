
from flask import Blueprint, jsonify, request
from app import db
from app.models import Station, SensorMeasurement, WildlifeDetection, Alert

api = Blueprint("api", __name__, url_prefix="/api")


# Route pour récupérer toutes les stations
@api.route("/stations", methods=["GET"])
def get_stations():
    stations = Station.query.all()

    result = []

    for station in stations:
        result.append({
            "id": station.id,
            "name": station.name,
            "created_at": station.created_at.isoformat()
        })

    return jsonify(result)
# Route pour enregistrer une mesure des capteurs
@api.route("/measurements", methods=["POST"])
def add_measurement():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Aucune donnée reçue"}), 400

    required_fields = [
        "station_id",
        "motion_detected",
        "light_level",
        "distance_cm"
    ]

    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Champ manquant : {field}"}), 400

    measurement = SensorMeasurement(
        station_id=data["station_id"],
        motion_detected=data["motion_detected"],
        light_level=data["light_level"],
        distance_cm=data["distance_cm"]
    )

    db.session.add(measurement)
    db.session.commit()

    return jsonify({
        "message": "Mesure enregistrée avec succès",
        "id": measurement.id
    }), 201


# Route pour récupérer toutes les détections animales
@api.route("/detections", methods=["GET"])
def get_detections():
    detections = WildlifeDetection.query.all()

    result = []

    for detection in detections:
        result.append({
            "id": detection.id,
            "station_id": detection.station_id,
            "animal_class": detection.animal_class,
            "confidence": detection.confidence,
            "risk_level": detection.risk_level,
            "timestamp": detection.timestamp.isoformat()
        })

    return jsonify(result)
  


    # Route pour récupérer toutes les mesures des capteurs
@api.route("/measurements", methods=["GET"])
def get_measurements():
    measurements = SensorMeasurement.query.all()

    result = []

    for measurement in measurements:
        result.append({
            "id": measurement.id,
            "station_id": measurement.station_id,
            "motion_detected": measurement.motion_detected,
            "light_level": measurement.light_level,
            "distance_cm": measurement.distance_cm,
            "timestamp": measurement.timestamp.isoformat()
        })

    return jsonify(result)

# Route pour enregistrer une détection animale
@api.route("/detections", methods=["POST"])
def add_detection():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Aucune donnée reçue"}), 400

    required_fields = [
        "station_id",
        "animal_class",
        "confidence",
        "risk_level"
    ]

    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Champ manquant : {field}"}), 400

    if data["risk_level"] not in ["low", "medium", "high"]:
        return jsonify({"error": "Niveau de risque invalide"}), 400

    detection = WildlifeDetection(
        station_id=data["station_id"],
        animal_class=data["animal_class"],
        confidence=data["confidence"],
        risk_level=data["risk_level"]
    )

    db.session.add(detection)
    db.session.commit()

    return jsonify({
        "message": "Détection animale enregistrée avec succès",
        "id": detection.id
    }), 201


# Route pour enregistrer une alerte
@api.route("/alerts", methods=["POST"])
def add_alert():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Aucune donnée reçue"}), 400

    required_fields = [
        "station_id",
        "alert_type",
        "risk_level"
    ]

    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Champ manquant : {field}"}), 400

    if data["risk_level"] not in ["low", "medium", "high"]:
        return jsonify({"error": "Niveau de risque invalide"}), 400

    alert = Alert(
        station_id=data["station_id"],
        alert_type=data["alert_type"],
        risk_level=data["risk_level"],
        message=data.get("message")
    )

    db.session.add(alert)
    db.session.commit()

    return jsonify({
        "message": "Alerte enregistrée avec succès",
        "id": alert.id
    }), 201

# Route pour récupérer toutes les alertes
@api.route("/alerts", methods=["GET"])
def get_alerts():
    alerts = Alert.query.all()

    result = []

    for alert in alerts:
        result.append({
            "id": alert.id,
            "station_id": alert.station_id,
            "alert_type": alert.alert_type,
            "risk_level": alert.risk_level,
            "message": alert.message,
            "is_resolved": alert.is_resolved,
            "timestamp": alert.timestamp.isoformat()
        })

    return jsonify(result)



    # Route pour marquer une alerte comme résolue
@api.route("/alerts/<int:alert_id>/resolve", methods=["PATCH"])
def resolve_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)

    alert.is_resolved = True
    db.session.commit()

    return jsonify({
        "message": "Alerte marquée comme résolue",
        "id": alert.id,
        "is_resolved": alert.is_resolved
    })