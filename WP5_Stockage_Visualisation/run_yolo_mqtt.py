from threading import Event

from app import create_app
from app.mqtt.yolo_client import start_yolo_mqtt

app = create_app()

client = start_yolo_mqtt(app)

print("WildTrack AI - Client MQTT YOLO demarre")
print("En attente des detections YOLO...")

try:
    Event().wait()
except KeyboardInterrupt:
    print("Arret du client MQTT YOLO...")
    client.loop_stop()
    client.disconnect()
