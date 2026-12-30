
from threading import Event

from app import create_app
from app.mqtt.mqtt_client import start_mqtt

app = create_app()

mqtt_client = start_mqtt(app)

print("WildTrack AI - Client MQTT démarré")
print("En attente des messages des capteurs...")

try:
    Event().wait()
except KeyboardInterrupt:
    print("Arrêt du client MQTT...")
    mqtt_client.loop_stop()
    mqtt_client.disconnect()
