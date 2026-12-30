
from datetime import datetime
from app import db


class Station(db.Model):
    __tablename__ = "stations"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class SensorMeasurement(db.Model):
    __tablename__ = "sensor_measurements"

    id = db.Column(db.Integer, primary_key=True)
    station_id = db.Column(db.Integer, db.ForeignKey("stations.id"), nullable=False)
    motion_detected = db.Column(db.Boolean, nullable=False)
    light_level = db.Column(db.Float, nullable=False)
    distance_cm = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


class WildlifeDetection(db.Model):
    __tablename__ = "wildlife_detections"

    id = db.Column(db.Integer, primary_key=True)
    station_id = db.Column(
        db.Integer,
        db.ForeignKey("stations.id"),
        nullable=False
    )

    # Informations sur l'animal détecté
    animal_class = db.Column(db.String(100), nullable=False)
    confidence = db.Column(db.Float, nullable=False)

    # Informations provenant du modèle YOLO
    model_name = db.Column(db.String(100), nullable=True)
    source_image = db.Column(db.String(255), nullable=True)
    bbox = db.Column(db.Text, nullable=True)

    # Le risque sera calculé ultérieurement au niveau Fog
    risk_level = db.Column(db.String(20), nullable=True)

    # Date et heure de la détection
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


class Alert(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    station_id = db.Column(db.Integer, db.ForeignKey("stations.id"), nullable=False)
    alert_type = db.Column(db.String(100), nullable=False)
    risk_level = db.Column(db.String(20), nullable=False)
    message = db.Column(db.String(255))
    is_resolved = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
