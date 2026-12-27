
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import cv2
import numpy as np
import onnxruntime as ort

# Chemins
model_path = ROOT / "models" / "yolo11n_best_int8.onnx"
image_path = ROOT / "deployment" / "tests" / "test_goat.jpg"
output_path = ROOT / "deployment" / "tests" / "result_goat_int8.jpg"

# Classes du dataset
class_names = [
    "Bear", "Deer", "Fox", "Goat", "Kurt", "Lynx",
    "Wild-Pig", "Wild-Piglet", "badger", "correcaminos",
    "coyote", "no_mask"
]

CONF_THRESHOLD = 0.25
IOU_THRESHOLD = 0.45
IMG_SIZE = 640

# Vérifier l'image
image = cv2.imread(str(image_path))

if image is None:
    raise FileNotFoundError(f"Image introuvable : {image_path}")

original_h, original_w = image.shape[:2]

# Prétraitement : redimensionnement avec conservation des proportions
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

# BGR -> RGB, normalisation et format attendu par YOLO
input_image = cv2.cvtColor(padded, cv2.COLOR_BGR2RGB)
input_image = input_image.astype(np.float32) / 255.0
input_tensor = np.transpose(input_image, (2, 0, 1))
input_tensor = np.expand_dims(input_tensor, axis=0)

# Charger le modèle ONNX
print("Chargement du modèle YOLO11n ONNX...")
session = ort.InferenceSession(
    str(model_path),
    providers=["CPUExecutionProvider"]
)

input_name = session.get_inputs()[0].name

# Inférence
print("Exécution de la détection...")
outputs = session.run(None, {input_name: input_tensor})

predictions = outputs[0][0].T

# Extraire les boîtes et les classes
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

    # Convertir centre/largeur/hauteur en coordonnées de boîte
    x1 = (x - w / 2 - left) / scale
    y1 = (y - h / 2 - top) / scale
    box_w = w / scale
    box_h = h / scale

    # Limiter les coordonnées à l'image originale
    x1 = max(0, min(original_w - 1, x1))
    y1 = max(0, min(original_h - 1, y1))
    box_w = max(0, min(original_w - x1, box_w))
    box_h = max(0, min(original_h - y1, box_h))

    boxes.append([
        int(x1), int(y1), int(box_w), int(box_h)
    ])
    scores.append(confidence)
    class_ids.append(class_id)

# Supprimer les détections qui se chevauchent
indices = cv2.dnn.NMSBoxes(
    boxes, scores, CONF_THRESHOLD, IOU_THRESHOLD
)

print("\nRésultats de détection :")

if len(indices) == 0:
    print("Aucun animal détecté avec le seuil actuel.")
else:
    for index in np.array(indices).flatten():
        x, y, w, h = boxes[index]
        confidence = scores[index]
        class_id = class_ids[index]
        label = class_names[class_id]

        print(f"{label} - confiance : {confidence:.2%}")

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

# Enregistrer l'image annotée
cv2.imwrite(str(output_path), image)

print(f"\nImage résultat enregistrée : {output_path}")
print("Test terminé.")
