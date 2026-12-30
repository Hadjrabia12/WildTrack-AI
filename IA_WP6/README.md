# WildTrack AI

Système AIoT de détection de la faune et de prévention des collisions routières (M2 I2A, UMBB 2026-2027).

## Contenu
- `notebooks/` : notebook IA (tâches 6.1 à 6.3 : dataset, YOLO11n/YOLO11s, ONNX, quantification INT8) et fusion avec les capteurs (tâche 3.1)
- `data/` : mesures capteurs simulées sous Wokwi (`capteurs_station01.json`) et événements fusionnés avec YOLO (`events_fusion.jsonl`)
- `models/` : YOLO11n, YOLO11s, YOLO11n ONNX, YOLO11n INT8
- `firmware/` : code ESP32 et modèle de risque


## Jeu de données
Animal Detection v3 (Roboflow, licence Public Domain), 12 classes, 7 192 images.
- Source d'origine : https://universe.roboflow.com/project-qnjnj/animal-detection-voyky/dataset/3
- (Google Drive) : https://drive.google.com/drive/folders/1RdO1Zy5uKYGdOC2f7k8rehFmNeyQb5aF

## Simulation (Wokwi)
- Acquisition des capteurs (PIR, LDR, HC-SR04), tâche 3.1 : https://wokwi.com/projects/481679647396406273
- Version adaptée d'acquisition des capteurspour (tâche 3.1) pour les tests d’intégration et de déploiement IA : https://wokwi.com/projects/484497803313522689
- Modèle de risque TinyML sur l'ESP32 (Edge), déploiement : https://wokwi.com/projects/483779573270065153


## Résultats 

| Modèle | Taille | mAP50 | Inférence CPU |
|---|---|---|---|
| YOLO11n PyTorch | 5.25 Mo | 0.722 | 130.9 ms |
| YOLO11s PyTorch | 18.3 Mo | 0.757 | 347.5 ms |
| YOLO11n ONNX | 10.18 Mo | 0.734 | 95.4 ms |
| YOLO11n INT8 | 3.07 Mo | 0.698 | 187.4 ms |

