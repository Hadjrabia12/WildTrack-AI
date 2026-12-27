
import os
import time
import statistics
import psutil
import numpy as np
import onnxruntime as ort

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")

MODELS = {
    "YOLO11n_FP32": os.path.join(MODELS_DIR, "yolo11n_best (1).onnx"),
    "YOLO11n_INT8": os.path.join(MODELS_DIR, "yolo11n_best_int8 (1).onnx"),
}

process = psutil.Process(os.getpid())


def measure_cpu(name, model_path):
    print(f"\n===== {name} =====")

    if not os.path.exists(model_path):
        print(f"ERREUR : modèle introuvable : {model_path}")
        return

    session = ort.InferenceSession(
        model_path,
        providers=["CPUExecutionProvider"]
    )

    input_info = session.get_inputs()[0]
    input_data = np.zeros((1, 3, 640, 640), dtype=np.float32)

    for _ in range(5):
        session.run(None, {input_info.name: input_data})

    cpu_samples = []
    inference_times = []

    for _ in range(30):
        cpu_before = process.cpu_percent(interval=None)

        start = time.perf_counter()
        session.run(None, {input_info.name: input_data})
        elapsed = (time.perf_counter() - start) * 1000

        cpu_after = process.cpu_percent(interval=0.1)

        inference_times.append(elapsed)
        cpu_samples.append(cpu_after)

    print(f"CPU moyen observé : {statistics.mean(cpu_samples):.2f} %")
    print(f"CPU maximal observé : {max(cpu_samples):.2f} %")
    print(f"Temps moyen d'inférence : {statistics.mean(inference_times):.2f} ms")
    print(f"Temps médian d'inférence : {statistics.median(inference_times):.2f} ms")

    del session


if __name__ == "__main__":
    print("BENCHMARK CPU - ONNX")
    print("Fournisseur : CPUExecutionProvider")
    print("Entrée : 1x3x640x640")
    print("Mesures : 30 inférences par modèle")

    for model_name, path in MODELS.items():
        measure_cpu(model_name, path)

    print("\nBenchmark CPU terminé.")
