import os
import csv
import json
import time
import uuid
import statistics
import threading
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

# Configuration exclusive au broker dedie WP7
BROKER = "100.94.57.99"
PORT = 1884
TOPIC = "wildtrack/wp7/benchmark/qos1/messages"

TOTAL_MESSAGES = 100
OUTPUT_DIR = os.path.join("IA_WP7", "results")

RUN_ID = str(uuid.uuid4())
RUN_TIMESTAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

CSV_PATH = os.path.join(
    OUTPUT_DIR,
    f"benchmark_mqtt_qos1_validation_{RUN_TIMESTAMP}.csv"
)

connected = threading.Event()
connection_ok = [False]

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id=f"wildtrack_wp7_edge_{RUN_ID[:12]}"
)

def on_connect(client, userdata, flags, reason_code, properties):
    print("Connexion MQTT :", reason_code)
    connection_ok[0] = (reason_code == 0)
    connected.set()

client.on_connect = on_connect

results = []
records = []
payload_sizes = []

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("========== CAMPAGNE MQTT QoS 1 WP7 ==========")
print("Broker :", BROKER)
print("Port :", PORT)
print("Topic :", TOPIC)
print("Run ID :", RUN_ID)
print("Messages prevus :", TOTAL_MESSAGES)
print("CSV :", CSV_PATH)

try:
    print("\nConnexion au broker dedie WP7...")
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()

    if not connected.wait(timeout=15):
        raise RuntimeError("Delai de connexion depasse.")

    if not connection_ok[0]:
        raise RuntimeError("Connexion MQTT refusee.")

    print("Connexion reussie.")
    print("\nDebut des 100 publications QoS 1...\n")

    for sequence in range(1, TOTAL_MESSAGES + 1):
        timestamp_utc = datetime.now(timezone.utc).isoformat()

        message = {
            "run_id": RUN_ID,
            "sequence": sequence,
            "station_id": "station01",
            "source": "wildtrack_wp7_edge",
            "test": "qos1_independent_receiver_validation",
            "timestamp_utc": timestamp_utc
        }

        payload = json.dumps(message).encode("utf-8")
        payload_sizes.append(len(payload))

        start = time.perf_counter()
        status = "failed"
        elapsed_ms = None
        error_message = ""

        try:
            info = client.publish(TOPIC, payload, qos=1)

            if info.rc != mqtt.MQTT_ERR_SUCCESS:
                error_message = f"publish_rc={info.rc}"
            else:
                info.wait_for_publish(timeout=10)
                elapsed_ms = (time.perf_counter() - start) * 1000

                if info.is_published():
                    status = "puback_confirmed"
                    results.append(elapsed_ms)
                    print(
                        f"{sequence}/{TOTAL_MESSAGES} : "
                        f"PUBACK confirme - {elapsed_ms:.2f} ms"
                    )
                else:
                    error_message = "PUBACK non confirme apres 10 secondes"
                    print(f"{sequence}/{TOTAL_MESSAGES} : {error_message}")

        except Exception as error:
            error_message = str(error)
            print(f"{sequence}/{TOTAL_MESSAGES} : erreur - {error_message}")

        records.append({
            "run_id": RUN_ID,
            "sequence": sequence,
            "timestamp_utc": timestamp_utc,
            "topic": TOPIC,
            "qos": 1,
            "payload_bytes": len(payload),
            "status": status,
            "puback_wait_ms": (
                f"{elapsed_ms:.4f}" if elapsed_ms is not None else ""
            ),
            "error": error_message
        })

    # Sauvegarder les 100 tentatives, y compris les echecs eventuels
    with open(CSV_PATH, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "run_id",
                "sequence",
                "timestamp_utc",
                "topic",
                "qos",
                "payload_bytes",
                "status",
                "puback_wait_ms",
                "error"
            ]
        )
        writer.writeheader()
        writer.writerows(records)

    print("\n========== BILAN EDGE ==========")
    print("Run ID :", RUN_ID)
    print("Publications tentees :", len(records))
    print("PUBACK confirmes :", len(results))
    print("Echecs :", len(records) - len(results))
    print("CSV Edge :", CSV_PATH)

    if results:
        print("RTT PUBACK moyen :", round(statistics.mean(results), 2), "ms")
        print("RTT PUBACK median :", round(statistics.median(results), 2), "ms")
        print("RTT PUBACK minimum :", round(min(results), 2), "ms")
        print("RTT PUBACK maximum :", round(max(results), 2), "ms")
        print(
            "Ecart-type :",
            round(statistics.stdev(results), 2) if len(results) > 1 else 0,
            "ms"
        )

    if payload_sizes:
        print(
            "Taille moyenne du payload :",
            round(statistics.mean(payload_sizes), 2),
            "octets"
        )

finally:
    try:
        client.disconnect()
    finally:
        client.loop_stop()
    print("\nConnexion MQTT fermee.")
