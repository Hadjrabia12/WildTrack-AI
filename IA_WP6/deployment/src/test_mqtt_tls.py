import json
import os
import ssl
import getpass
import threading
import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "8883"))
USERNAME = os.getenv("MQTT_USERNAME", "")
TOPIC = os.getenv("MQTT_TOPIC", "wildtrack/station01/detection")

if not USERNAME:
    raise RuntimeError("Configurez la variable MQTT_USERNAME avant utilisation.")

password = getpass.getpass("Mot de passe MQTT : ")

connected = threading.Event()
connection_ok = [False]

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="wildtrack_test_client"
)

client.username_pw_set(USERNAME, password)
client.tls_set(
    ca_certs=os.getenv("MQTT_CA_CERT", "ca.crt"),
    cert_reqs=ssl.CERT_REQUIRED,
    tls_version=ssl.PROTOCOL_TLS_CLIENT
)

def on_connect(client, userdata, flags, reason_code, properties):
    print("Code de connexion MQTT :", reason_code)
    connection_ok[0] = (reason_code == 0)
    connected.set()

client.on_connect = on_connect

try:
    print("\nConnexion au broker avec TLS...")
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()

    if not connected.wait(timeout=15):
        print("ERREUR : délai de connexion dépassé.")
    elif connection_ok[0]:
        print("\nConnexion MQTT avec TLS réussie !")

        message = {
            "station_id": "station01",
            "source": "wildtrack_edge_client",
            "test": "publication MQTT TLS"
        }

        info = client.publish(TOPIC, json.dumps(message), qos=1)
        info.wait_for_publish(timeout=10)

        if info.is_published():
            print("PUBLICATION REUSSIE !")
            print("Topic :", TOPIC)
            print("Message :", json.dumps(message))
        else:
            print("Publication non confirmée.")
    else:
        print("Échec de l'authentification ou de la connexion MQTT.")

except ssl.SSLCertVerificationError as e:
    print("ERREUR CERTIFICAT TLS :", e)
except Exception as e:
    print("ERREUR :", repr(e))
finally:
    client.loop_stop()
    client.disconnect()
