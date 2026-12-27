
from pathlib import Path
import os
import cv2
import numpy as np
import onnxruntime as ort
import paho.mqtt.client as mqtt
import ssl
import json
import getpass
import threading
from datetime import datetime, timezone

# ==========================================
# CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[2]
model_path = ROOT / "models" / "yolo11n_best.onnx"
image_path = ROOT / "deployment" / "tests" / "test_deer.jpg"
output_path = ROOT / "deployment" / "tests" / "result_deer_mqtt.jpg"
ca_path = Path(os.getenv("MQTT_CA_CERT", "ca.crt"))

class_names = [
    "Bear", "Deer", "Fox", "Goat", "Kurt", "Lynx",
    "Wild-Pig", "Wild-Piglet", "badger", "correcaminos",
    "coyote", "no_mask"
]

CONF_THRESHOLD = 0.25
IOU_THRESHOLD = 0.45
IMG_SIZE = 640

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "8883"))
USERNAME = os.getenv("MQTT_USERNAME", "")
TOPIC = os.getenv("MQTT_TOPIC", "wildtrack/station01/detection")

# ==========================================
# VERIFICATION DES FICHIERS
# ==========================================

if not USERNAME:
    raise RuntimeError("Configurez la variable MQTT_USERNAME avant utilisation.")

for path in [model_path, image_path, ca_path]:
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")

# ==========================================
# CHARGEMENT DE L'IMAGE
# ==========================================

image = cv2.imread(str(image_path))

if image is None:
    raise FileNotFoundError(f"Image illisible : {image_path}")

original_h, original_w = image.shape[:2]

# ==========================================
# PRETRAITEMENT YOLO
# ==========================================

scale = min(IMG_SIZE / original_w, IMG_SIZE / original_h)

new_w = int(round(original_w * scale))
new_h = int(round(original_h * scale))

resized = cv2.resize(image, (new_w, new_h))

pad_w = IMG_SIZE - new_w
pad_h = IMG_SIZE - new_h

left = pad_w // 2
right = pad_w - left
top = pad_h // 2
bottom = pad_h - top

padded = cv2.copyMakeBorder(
    resized, top, bottom, left, right,
    cv2.BORDER_CONSTANT, value=(114, 114, 114)
)

input_image = cv2.cvtColor(padded, cv2.COLOR_BGR2RGB)
input_image = input_image.astype(np.float32) / 255.0
input_tensor = np.transpose(input_image, (2, 0, 1))
input_tensor = np.expand_dims(input_tensor, axis=0)

# ==========================================
# CHARGEMENT ET INFERENCE YOLO
# ==========================================

print("Chargement du modèle YOLO11n ONNX...")

session = ort.InferenceSession(
    str(model_path),
    providers=["CPUExecutionProvider"]
)

input_name = session.get_inputs()[0].name

print("Exécution de la détection...")

outputs = session.run(None, {input_name: input_tensor})
predictions = outputs[0][0].T

boxes = []
scores = []
class_ids = []

for prediction in predictions:
    x, y, w, h = prediction[:4]
    class_scores = prediction[4:]

    class_id = int(np.argmax(class_scores))
    confidence = float(class_scores[class_id])

    if confidence < CONF_THRESHOLD:
        continue

    x1 = (x - w / 2 - left) / scale
    y1 = (y - h / 2 - top) / scale

    box_w = w / scale
    box_h = h / scale

    x1 = max(0, min(original_w - 1, x1))
    y1 = max(0, min(original_h - 1, y1))

    box_w = max(0, min(original_w - x1, box_w))
    box_h = max(0, min(original_h - y1, box_h))

    boxes.append([int(x1), int(y1), int(box_w), int(box_h)])
    scores.append(confidence)
    class_ids.append(class_id)

indices = cv2.dnn.NMSBoxes(
    boxes, scores, CONF_THRESHOLD, IOU_THRESHOLD
)

# ==========================================
# CONSTRUCTION DES RESULTATS JSON
# ==========================================

detections = []

print("\nRésultats de détection :")

if len(indices) != 0:
    for index in np.array(indices).flatten():

        x, y, w, h = boxes[index]
        confidence = scores[index]
        class_id = class_ids[index]
        label = class_names[class_id]

        print(f"{label} - confiance : {confidence:.2%}")

        detections.append({
            "class": label,
            "confidence": round(confidence, 4),
            "bbox": {
                "x": x,
                "y": y,
                "width": w,
                "height": h
            }
        })

        cv2.rectangle(
            image, (x, y), (x + w, y + h),
            (0, 255, 0), 2
        )

        cv2.putText(
            image,
            f"{label} {confidence:.2f}",
            (x, max(20, y - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )
else:
    print("Aucun animal détecté.")

# ==========================================
# SAUVEGARDE IMAGE ANNOTEE
# ==========================================

cv2.imwrite(str(output_path), image)

print(f"\nImage résultat enregistrée : {output_path}")

# ==========================================
# PREPARATION DU MESSAGE MQTT
# ==========================================

payload = {
    "station_id": "station01",
    "model": "YOLO11n_ONNX_FP32",
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "source_image": image_path.name,
    "detection_count": len(detections),
    "detections": detections
}

print("\nMessage JSON préparé :")
print(json.dumps(payload, indent=2))

# ==========================================
# PUBLICATION MQTT AVEC TLS
# ==========================================

password = getpass.getpass("\nMot de passe MQTT : ")

connected = threading.Event()
connection_ok = [False]

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="wildtrack_detection_client"
)

client.username_pw_set(USERNAME, password)

client.tls_set(
    ca_certs=str(ca_path),
    cert_reqs=ssl.CERT_REQUIRED,
    tls_version=ssl.PROTOCOL_TLS_CLIENT
)

def on_connect(client, userdata, flags, reason_code, properties):
    print("Code de connexion MQTT :", reason_code)
    connection_ok[0] = (reason_code == 0)
    connected.set()

client.on_connect = on_connect

try:
    print("\nConnexion au broker Mosquitto avec TLS...")

    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()

    if not connected.wait(timeout=15):
        raise TimeoutError("Délai de connexion MQTT dépassé.")

    if not connection_ok[0]:
        raise ConnectionError("Connexion ou authentification MQTT refusée.")

    print("Connexion MQTT avec TLS réussie !")

    info = client.publish(
        TOPIC,
        json.dumps(payload),
        qos=1
    )

    info.wait_for_publish(timeout=15)

    if info.is_published():
        print("\nPUBLICATION YOLO REUSSIE !")
        print("Topic :", TOPIC)
        print("Nombre de détections :", len(detections))
    else:
        print("Publication non confirmée.")

except Exception as error:
    print("\nERREUR MQTT :", repr(error))

finally:
    if client.is_connected():
        client.disconnect()

    client.loop_stop()

print("\nTraitement terminé.")
