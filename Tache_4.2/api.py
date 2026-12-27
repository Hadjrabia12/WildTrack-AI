
from flask import Flask, jsonify
import paho.mqtt.client as mqtt
import json

# =====================================
# CONFIGURATION MQTT
# =====================================

MQTT_HOST = "100.94.57.99"
MQTT_PORT = 1883
MQTT_TOPIC = "wildtrack/station01/sensors"

MQTT_USER = "wildtrack_user"
MQTT_PASSWORD = "nouha1234"

# =====================================
# CREATION DE L'APPLICATION FLASK
# =====================================

app = Flask(__name__)

# Dernieres donnees recues
last_sensor_data = {}

# =====================================
# CONNEXION MQTT
# =====================================

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("API connectee au broker MQTT prive !")
        client.subscribe(MQTT_TOPIC, qos=1)
        print("Abonnement au topic :", MQTT_TOPIC)
    else:
        print("Erreur de connexion MQTT :", reason_code)


def on_message(client, userdata, msg):
    global last_sensor_data

    try:
        last_sensor_data = json.loads(msg.payload.decode("utf-8"))
        print("Nouvelle mesure recue :", last_sensor_data)

    except json.JSONDecodeError:
        print("Erreur : message JSON invalide")


mqtt_client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="WildTrack_API"
)

mqtt_client.username_pw_set(MQTT_USER, MQTT_PASSWORD)

mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

mqtt_client.connect(MQTT_HOST, MQTT_PORT, 60)
mqtt_client.loop_start()

# =====================================
# ROUTE HTTP / REST
# =====================================

@app.route("/api/stations/station01/sensors", methods=["GET"])
def get_sensor_data():

    if not last_sensor_data:
        return jsonify({
            "message": "Aucune donnee recue pour le moment"
        }), 404

    return jsonify(last_sensor_data)


# =====================================
# LANCEMENT DE L'API
# =====================================

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
