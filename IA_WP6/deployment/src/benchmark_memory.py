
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


def measure_memory(name, model_path):
    print(f"\n===== {name} =====")

    if not os.path.exists(model_path):
        print(f"ERREUR : modèle introuvable : {model_path}")
        return

    ram_before = process.memory_info().rss / (1024 ** 2)

    session = ort.InferenceSession(
        model_path,
        providers=["CPUExecutionProvider"]
    )

    input_info = session.get_inputs()[0]
    input_data = np.zeros(
        (1, 3, 640, 640),
        dtype=np.float32
    )

    for _ in range(5):
        session.run(None, {input_info.name: input_data})

    ram_after_load = process.memory_info().rss / (1024 ** 2)

    measurements = []

    for _ in range(30):
        session.run(None, {input_info.name: input_data})
        measurements.append(
            process.memory_info().rss / (1024 ** 2)
        )

    ram_peak = max(measurements)
    ram_average = statistics.mean(measurements)

    print(f"RAM avant chargement : {ram_before:.2f} MB")
    print(f"RAM après chargement : {ram_after_load:.2f} MB")
    print(f"RAM moyenne pendant inférence : {ram_average:.2f} MB")
    print(f"RAM maximale observée : {ram_peak:.2f} MB")
    print(f"Surcoût après chargement : {ram_after_load - ram_before:.2f} MB")

    del session


if __name__ == "__main__":
    print("BENCHMARK MÉMOIRE RAM - ONNX")
    print("Fournisseur : CPUExecutionProvider")
    print("Entrée : tenseur 1x3x640x640")
    print("Mesures : 30 inférences par modèle")

    for model_name, path in MODELS.items():
        measure_memory(model_name, path)

    print("\nBenchmark mémoire terminé.")
