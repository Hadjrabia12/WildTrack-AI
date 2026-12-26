# WildTrack AI

Système AIoT de détection de la faune et de prévention des collisions routières (M2 I2A, UMBB 2026-2027).

## Contenu
- `notebooks/` : notebook IA (tâches 6.1 à 6.3 : dataset, YOLO11n/YOLO11s, ONNX, quantification INT8) et fusion avec les capteurs (tâche 3.1)
- `data/` : mesures capteurs simulées sous Wokwi (`capteurs_station01.json`) et événements fusionnés avec YOLO (`events_fusion.jsonl`)
- `models/` : YOLO11n, YOLO11s, YOLO11n ONNX, YOLO11n INT8
- `firmware/` : code ESP32 et modèle de risque
- `docs/` : rapport
