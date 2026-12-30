
import csv
import json
import time
import threading
import statistics
from pathlib import Path

import paho.mqtt.client as mqtt

BROKER = "127.0.0.1"
PORT = 1883
REQUEST_TOPIC = "wildtrack/wp7_test/edge/request"
RESPONSE_TOPIC = "wildtrack/wp7_test/edge/response"
TOTAL = 100

fog_connected = threading.Event()
edge_connected = threading.Event()
fog_subscribed = threading.Event()
edge_subscribed = threading.Event()

pending = {}
results = []
lock = threading.Lock()


def fog_on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        fog_connected.set()
        client.subscribe(REQUEST_TOPIC, qos=1)


def fog_on_subscribe(client, userdata, mid, reason_code_list, properties):
    if reason_code_list and reason_code_list[0] == 1:
        fog_subscribed.set()


def fog_on_message(client, userdata, message):
    request = json.loads(message.payload.decode("utf-8"))

    response = {
        "sequence": request["sequence"],
        "status": "processed"
    }

    client.publish(
        RESPONSE_TOPIC,
        json.dumps(response),
        qos=1
    )


def edge_on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        edge_connected.set()
        client.subscribe(RESPONSE_TOPIC, qos=1)


def edge_on_subscribe(client, userdata, mid, reason_code_list, properties):
    if reason_code_list and reason_code_list[0] == 1:
        edge_subscribed.set()


def edge_on_message(client, userdata, message):
    response = json.loads(message.payload.decode("utf-8"))
    sequence = response["sequence"]

    with lock:
        start = pending.pop(sequence, None)

    if start is not None:
        elapsed_ms = (time.perf_counter() - start) * 1000

        with lock:
            results.append({
                "sequence": sequence,
                "rtt_ms": elapsed_ms,
                "status": response["status"]
            })


fog = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="wildtrack_wp7_fog_local"
)

edge = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="wildtrack_wp7_edge_local"
)

fog.on_connect = fog_on_connect
fog.on_subscribe = fog_on_subscribe
fog.on_message = fog_on_message

edge.on_connect = edge_on_connect
edge.on_subscribe = edge_on_subscribe
edge.on_message = edge_on_message

try:
    print("Connexion des clients au broker local...")

    fog.connect(BROKER, PORT, 60)
    edge.connect(BROKER, PORT, 60)

    fog.loop_start()
    edge.loop_start()

    if not fog_connected.wait(10):
        raise RuntimeError("Connexion Fog impossible.")

    if not edge_connected.wait(10):
        raise RuntimeError("Connexion Edge impossible.")

    if not fog_subscribed.wait(10):
        raise RuntimeError("Abonnement Fog non confirme.")

    if not edge_subscribed.wait(10):
        raise RuntimeError("Abonnement Edge non confirme.")

    print("Edge et Fog connectes.")
    print("Debut des 100 echanges...\n")

    for sequence in range(1, TOTAL + 1):
        with lock:
            pending[sequence] = time.perf_counter()

        payload = {
            "sequence": sequence,
            "source": "edge_local",
            "type": "rtt_request"
        }

        info = edge.publish(
            REQUEST_TOPIC,
            json.dumps(payload),
            qos=1
        )

        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            with lock:
                pending.pop(sequence, None)
            print(f"{sequence}: publication refusee")
            continue

        info.wait_for_publish(timeout=5)

        if not info.is_published():
            with lock:
                pending.pop(sequence, None)
            print(f"{sequence}: PUBACK non confirme")
            continue

        deadline = time.monotonic() + 5

        while time.monotonic() < deadline:
            with lock:
                received = any(
                    item["sequence"] == sequence for item in results
                )

            if received:
                break

            time.sleep(0.005)
        else:
            with lock:
                pending.pop(sequence, None)
            print(f"{sequence}: reponse Fog absente")

    results.sort(key=lambda item: item["sequence"])

    output = Path("IA_WP7/results/benchmark_rtt_edge_fog_local.csv")
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["sequence", "rtt_ms", "status"]
        )
        writer.writeheader()
        writer.writerows(results)

    print("\n========== BILAN ==========")
    print(f"Echanges reussis : {len(results)}/{TOTAL}")

    if results:
        values = [item["rtt_ms"] for item in results]
        print(f"RTT moyenne : {statistics.mean(values):.2f} ms")
        print(f"Mediane : {statistics.median(values):.2f} ms")
        print(f"Minimum : {min(values):.2f} ms")
        print(f"Maximum : {max(values):.2f} ms")
        print(
            f"Ecart-type : "
            f"{statistics.stdev(values) if len(values) > 1 else 0:.2f} ms"
        )

    print(f"CSV enregistre : {output}")

finally:
    fog.disconnect()
    edge.disconnect()
    fog.loop_stop()
    edge.loop_stop()
    print("Clients deconnectes.")
