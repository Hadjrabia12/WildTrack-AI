import csv
import json
import time
import uuid
import threading
import statistics
from pathlib import Path

import paho.mqtt.client as mqtt

# ==========================================
# CONFIGURATION EDGE - PC KATIA
# ==========================================

BROKER = "100.94.57.99"
PORT = 1884

REQUEST_TOPIC = "wildtrack/wp7/benchmark/edgefog/request"
RESPONSE_TOPIC = "wildtrack/wp7/benchmark/edgefog/response"

TOTAL = 100
TIMEOUT = 10

# ==========================================
# VARIABLES DE SYNCHRONISATION
# ==========================================

connected = threading.Event()
subscribed = threading.Event()
condition = threading.Condition()

run_id = uuid.uuid4().hex
responses = {}

# ==========================================
# CALLBACK CONNEXION MQTT
# ==========================================

def on_connect(client, userdata, flags, reason_code, properties):
    code = getattr(reason_code, "value", reason_code)

    if code == 0:
        connected.set()
        print("Connexion MQTT au Fog OK")
        client.subscribe(RESPONSE_TOPIC, qos=1)
    else:
        print("Connexion MQTT refusee :", reason_code)


# ==========================================
# CALLBACK ABONNEMENT
# ==========================================

def on_subscribe(client, userdata, mid, reason_code_list, properties):
    if reason_code_list:
        code = getattr(reason_code_list[0], "value",
                       reason_code_list[0])

        if code in (0, 1):
            subscribed.set()
            print("Abonnement au topic de reponse OK")
        else:
            print("Abonnement refuse :", reason_code_list[0])


# ==========================================
# CALLBACK RECEPTION REPONSE FOG
# ==========================================

def on_message(client, userdata, message):

    try:
        data = json.loads(message.payload.decode("utf-8"))

        if data.get("run_id") != run_id:
            return

        sequence = data.get("sequence")

        with condition:
            responses[sequence] = time.perf_counter_ns()
            condition.notify_all()

    except Exception as error:
        print("Erreur de reception :", error)


# ==========================================
# CREATION CLIENT MQTT EDGE
# ==========================================

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="wildtrack_wp7_edge_benchmark_" + run_id[:8]
)

client.on_connect = on_connect
client.on_subscribe = on_subscribe
client.on_message = on_message

results = []

# ==========================================
# EXECUTION DU BENCHMARK
# ==========================================

try:

    print("Connexion au Fog via Tailscale...")

    client.connect(BROKER, PORT, 60)
    client.loop_start()

    if not connected.wait(10):
        raise RuntimeError("Connexion au broker impossible.")

    if not subscribed.wait(10):
        raise RuntimeError("Abonnement au topic de reponse impossible.")

    print("Edge connecte. Fog accessible.")
    print("Demarrage des 100 echanges MQTT...\n")

    for sequence in range(1, TOTAL + 1):

        payload = {
            "run_id": run_id,
            "sequence": sequence,
            "source": "edge_pc",
            "type": "rtt_request"
        }

        start_ns = time.perf_counter_ns()

        info = client.publish(
            REQUEST_TOPIC,
            json.dumps(payload),
            qos=1
        )

        if info.rc != mqtt.MQTT_ERR_SUCCESS:

            print(f"{sequence}/100 : publication impossible")

            results.append({
                "sequence": sequence,
                "rtt_ms": "",
                "status": "publish_error"
            })

            continue

        info.wait_for_publish(timeout=TIMEOUT)

        if not info.is_published():

            print(f"{sequence}/100 : PUBACK non confirme")

            results.append({
                "sequence": sequence,
                "rtt_ms": "",
                "status": "puback_timeout"
            })

            continue

        with condition:

            received = condition.wait_for(
                lambda: sequence in responses,
                timeout=TIMEOUT
            )

            if received:

                end_ns = responses.pop(sequence)

                rtt_ms = (end_ns - start_ns) / 1_000_000

                results.append({
                    "sequence": sequence,
                    "rtt_ms": round(rtt_ms, 4),
                    "status": "processed"
                })

                print(f"{sequence}/100 : {rtt_ms:.2f} ms")

            else:

                results.append({
                    "sequence": sequence,
                    "rtt_ms": "",
                    "status": "response_timeout"
                })

                print(f"{sequence}/100 : reponse Fog absente")

    # ======================================
    # ENREGISTREMENT CSV
    # ======================================

    output = (
        Path(__file__).resolve().parents[1]
        / "results"
        / "benchmark_rtt_edge_fog_distributed.csv"
    )

    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["sequence", "rtt_ms", "status"]
        )

        writer.writeheader()
        writer.writerows(results)

    # ======================================
    # STATISTIQUES
    # ======================================

    successful = [
        row["rtt_ms"]
        for row in results
        if row["status"] == "processed"
    ]

    print("\n========== BILAN EDGE-FOG DISTRIBUE ==========")

    print(f"Echanges reussis : {len(successful)}/{TOTAL}")
    print(f"Echanges echoues : {TOTAL - len(successful)}/{TOTAL}")

    if successful:

        print(f"RTT moyenne : {statistics.mean(successful):.2f} ms")
        print(f"Mediane : {statistics.median(successful):.2f} ms")
        print(f"Minimum : {min(successful):.2f} ms")
        print(f"Maximum : {max(successful):.2f} ms")

        ecart_type = (
            statistics.stdev(successful)
            if len(successful) > 1 else 0
        )

        print(f"Ecart-type : {ecart_type:.2f} ms")

    print(f"CSV enregistre : {output}")

finally:

    client.disconnect()
    client.loop_stop()

    print("Client Edge deconnecte.")
