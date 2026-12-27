from pathlib import Path
import onnxruntime as ort
import numpy as np
import time
import statistics

models = {
    "YOLO11n_FP32": Path("06_deploiement/models/yolo11n_best (1).onnx"),
    "YOLO11n_INT8": Path("06_deploiement/models/yolo11n_best_int8 (1).onnx"),
}

dummy_input = np.zeros((1, 3, 640, 640), dtype=np.float32)

for name, model_path in models.items():
    print(f"\n===== {name} =====")

    if not model_path.exists():
        print(f"ERREUR : modèle introuvable : {model_path}")
        continue

    session = ort.InferenceSession(
        str(model_path),
        providers=["CPUExecutionProvider"]
    )

    input_name = session.get_inputs()[0].name

    print("Échauffement : 5 inférences...")
    for _ in range(5):
        session.run(None, {input_name: dummy_input})

    times = []
    print("Mesure : 30 inférences...")
    for _ in range(30):
        start = time.perf_counter()
        session.run(None, {input_name: dummy_input})
        times.append((time.perf_counter() - start) * 1000)

    print(f"Moyenne : {statistics.mean(times):.2f} ms")
    print(f"Médiane : {statistics.median(times):.2f} ms")
    print(f"Minimum : {min(times):.2f} ms")
    print(f"Maximum : {max(times):.2f} ms")
    print(f"Ecart-type : {statistics.stdev(times):.2f} ms")

print("\nBenchmark terminé.")
