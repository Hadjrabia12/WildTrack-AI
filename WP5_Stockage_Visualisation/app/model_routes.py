import hashlib
import os
import tempfile

import requests
from flask import Blueprint, jsonify, send_file

model_api = Blueprint("model_api", __name__, url_prefix="/api/modele")

DRIVE_FILE_ID = "1OlOvHiNvPCmU5xqjbOoRkLCp1VQsla10"

EXPECTED_SHA256 = (
    "3272FD2ACD1EE74BBDBC339A5E6388271"
    "E5E9B66ED11F6FBC02F251704479A71"
)

MODEL_FILENAME = "yolo11n_best_cloud.onnx"

MODEL_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "models"
)

MODEL_PATH = os.path.join(MODEL_DIR, MODEL_FILENAME)


def calculate_sha256(path):
    digest = hashlib.sha256()

    with open(path, "rb") as model_file:
        for chunk in iter(
            lambda: model_file.read(1024 * 1024), b""
        ):
            digest.update(chunk)

    return digest.hexdigest()


@model_api.route("/latest", methods=["GET"])
def latest_model():
    return jsonify({
        "model": "YOLO11n",
        "format": "ONNX",
        "version": "FP32",
        "filename": MODEL_FILENAME,
        "sha256": EXPECTED_SHA256,
        "download_endpoint": "/api/modele/download",
        "synchronization_endpoint": "/api/modele/synchroniser"
    })


@model_api.route("/synchroniser", methods=["POST"])
def synchronize_model():
    os.makedirs(MODEL_DIR, exist_ok=True)

    url = (
        "https://drive.google.com/uc"
        f"?export=download&id={DRIVE_FILE_ID}"
    )

    temporary_path = None

    try:
        with requests.get(
            url, stream=True, timeout=120
        ) as response:
            response.raise_for_status()

            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=MODEL_DIR,
                delete=False,
                suffix=".part"
            ) as temporary_file:

                temporary_path = temporary_file.name

                for chunk in response.iter_content(
                    chunk_size=1024 * 1024
                ):
                    if chunk:
                        temporary_file.write(chunk)

        downloaded_hash = calculate_sha256(temporary_path)

        if downloaded_hash.lower() != EXPECTED_SHA256.lower():
            os.remove(temporary_path)

            return jsonify({
                "status": "error",
                "message": (
                    "Empreinte SHA256 invalide. "
                    "Modèle refusé."
                )
            }), 422

        os.replace(temporary_path, MODEL_PATH)

        return jsonify({
            "status": "success",
            "message": "Modèle Cloud téléchargé et vérifié.",
            "filename": MODEL_FILENAME,
            "size_bytes": os.path.getsize(MODEL_PATH),
            "sha256": downloaded_hash
        })

    except requests.RequestException as error:
        if temporary_path and os.path.exists(temporary_path):
            os.remove(temporary_path)

        return jsonify({
            "status": "error",
            "message": f"Échec du téléchargement Cloud : {error}"
        }), 502

    except OSError as error:
        if temporary_path and os.path.exists(temporary_path):
            os.remove(temporary_path)

        return jsonify({
            "status": "error",
            "message": f"Erreur lors de l'enregistrement : {error}"
        }), 500


@model_api.route("/download", methods=["GET"])
def download_model():
    if not os.path.isfile(MODEL_PATH):
        return jsonify({
            "status": "error",
            "message": "Aucun modèle synchronisé dans le Fog."
        }), 404

    return send_file(
        MODEL_PATH,
        as_attachment=True,
        download_name=MODEL_FILENAME,
        mimetype="application/octet-stream"
    )