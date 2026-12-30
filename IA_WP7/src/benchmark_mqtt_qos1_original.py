import os
import json
import ssl
import time
import getpass
import statistics
import threading
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "8883"))
USERNAME = os.getenv("MQTT_USERNAME", "")
TOPIC = os.getenv("MQTT_TOPIC", "wildtrack/station01/benchmark")
CA_CERT = os.getenv("MQTT_CA_CERT", "ca.crt")

if not USERNAME:
    raise RuntimeError("MQTT_USERNAME non configure.")

password = getpass.getpass("Mot de passe MQTT : ")

connected = threading.Event()
connection_ok = [False]

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="wildtrack_benchmark_100"
)

client.username_pw_set(USERNAME, password)
client.tls_set(
    ca_certs=CA_CERT,
    cert_reqs=ssl.CERT_REQUIRED,
    tls_version=ssl.PROTOCOL_TLS_CLIENT
)

def on_connect(client, userdata, flags, reason_code, properties):
    print("Connexion MQTT :", reason_code)
    connection_ok[0] = (reason_code == 0)
    connected.set()

client.on_connect = on_connect

results = []
failed = 0
payload_sizes = []

try:
    print("\nConnexion au broker...")
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()

    if not connected.wait(timeout=15):
        raise RuntimeError("Delai de connexion depasse.")

    if not connection_ok[0]:
        raise RuntimeError("Connexion MQTT refusee.")

    print("Connexion reussie.")
    print("Topic :", TOPIC)
    print("Debut des 100 publications QoS 1...\n")

    for sequence in range(1, 101):
        message = {
            "station_id": "station01",
            "source": "wildtrack_wp7_benchmark",
            "test": "qos1_rtt",
            "sequence": sequence,
            "timestamp_utc": datetime.now(timezone.utc).isoformat()
        }

        payload = json.dumps(message).encode("utf-8")
        payload_sizes.append(len(payload))

        start = time.perf_counter()
        info = client.publish(TOPIC, payload, qos=1)

        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            failed += 1
            print(f"{sequence}/100 : publication refusee, rc={info.rc}")
            continue

        try:
            info.wait_for_publish(timeout=10)
            elapsed_ms = (time.perf_counter() - start) * 1000

            if info.is_published():
                results.append(elapsed_ms)
                print(f"{sequence}/100 : PUBACK confirme - {elapsed_ms:.2f} ms")
            else:
                failed += 1
                print(f"{sequence}/100 : PUBACK non confirme")

        except Exception as error:
            failed += 1
            print(f"{sequence}/100 : erreur - {error}")

    print("\n========== RESULTATS BENCHMARK MQTT QoS 1 ==========")
    print("Publications demandees :", 100)
    print("PUBACK confirmes :", len(results))
    print("Echecs ou delais depasses :", failed)
    print("Taille moyenne du payload :", round(statistics.mean(payload_sizes), 2), "octets")

    if results:
        print("RTT moyen :", round(statistics.mean(results), 2), "ms")
        print("RTT median :", round(statistics.median(results), 2), "ms")
        print("RTT minimum :", round(min(results), 2), "ms")
        print("RTT maximum :", round(max(results), 2), "ms")
        print("Ecart-type :", round(statistics.stdev(results), 2) if len(results) > 1 else 0, "ms")

        output = os.path.join("IA_WP7", "results", "benchmark_mqtt_qos1.csv")
        with open(output, "w", encoding="utf-8") as file:
            file.write("sequence,rtt_ms\n")
            for index, value in enumerate(results, start=1):
                file.write(f"{index},{value:.4f}\n")

        print("Fichier CSV :", output)
    else:
        print("Aucune mesure RTT valide. Aucun CSV cree.")

finally:
    client.disconnect()
    client.loop_stop()
    print("\nConnexion MQTT fermee.")
