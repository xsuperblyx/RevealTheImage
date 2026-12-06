
from flask import Flask, render_template, request, jsonify, send_file
import socket
import qrcode
import io
import base64
import uuid
import time
import os
import math
import cv2
import numpy as np

from image_processing.blur import apply_blur
from image_processing.pixelation import apply_pixelation
from image_processing.noise import apply_noise

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

TEAMS = {}

LEVEL_DURATION = 15
ROUND_DURATION = 45

LEVEL_POINTS = {
    1: 10,
    2: 7,
    3: 5
}

# Коэффициенты ослабления обработки на каждом уровне.
LEVEL_FACTORS = {
    1: 1.0,
    2: 0.65,
    3: 0.30
}

game = {
    "round": 0,
    "active": False,
    "revealed": False,
    "scored": False,

    "duration": ROUND_DURATION,
    "started_at": None,
    "ends_at": None,
    "current_level": 1,

    "correct_answer": "",
    "answers": [],

    "image_path": None,
    "method": "blur",

    "strength": 31,
    "parameter2": 0
}


# -----------------------------
# IMAGE PROCESSING
# -----------------------------

def process_image(image):
    method = game["method"]
    level = game["current_level"]

    factor = LEVEL_FACTORS[level]

    strength = game["strength"]
    parameter2 = game["parameter2"]

    if method == "blur":
        kernel_size = max(1, int(round(strength * factor)))

        if kernel_size % 2 == 0:
            kernel_size += 1

        sigma = float(parameter2) * factor

        return apply_blur(
            image,
            kernel_size,
            sigma
        )

    if method == "pixelation":
        pixel_size = max(
            2,
            int(round(strength * factor))
        )

        return apply_pixelation(
            image,
            pixel_size,
            parameter2
        )

    if method == "noise":
        intensity = float(strength) * factor

        return apply_noise(
            image,
            intensity,
            parameter2
        )

    return image


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def normalize_answer(answer):
    return " ".join(
        answer.casefold().replace("ё", "е").split()
    )


# -----------------------------
# GAME TIMER AND LEVELS
# -----------------------------

def get_current_level():
    if not game["started_at"]:
        return 1

    elapsed = time.time() - game["started_at"]

    level = int(elapsed // LEVEL_DURATION) + 1

    return min(3, max(1, level))


def update_game_clock():
    if not game["active"]:
        return

    now = time.time()

    if now >= game["ends_at"]:
        finish_round()
        return

    game["current_level"] = get_current_level()


def finish_round():
    if game["revealed"]:
        return

    game["active"] = False
    game["current_level"] = 3

    if not game["scored"]:
        for answer in game["answers"]:
            is_correct = (
                normalize_answer(answer["answer"])
                == normalize_answer(game["correct_answer"])
            )

            points = (
                answer["points_for_correct"]
                if is_correct else 0
            )

            answer["correct"] = is_correct
            answer["points"] = points
            answer["awarded"] = True

            if answer["team"] in TEAMS:
                TEAMS[answer["team"]] += points

        game["scored"] = True

    game["revealed"] = True


def get_remaining_time():
    if not game["active"] or not game["ends_at"]:
        return 0

    return max(
        0,
        math.ceil(game["ends_at"] - time.time())
    )


# -----------------------------
# NETWORK
# -----------------------------

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()

    return ip


def generate_qr(url):
    qr = qrcode.make(url)
    buffer = io.BytesIO()
    qr.save(buffer, format="PNG")

    return base64.b64encode(
        buffer.getvalue()
    ).decode()


# -----------------------------
# PAGES
# -----------------------------

@app.route("/")
@app.route("/admin")
def admin():
    return render_template("admin.html")


@app.route("/screen")
def screen():
    return render_template("screen.html")


@app.route("/join")
def join():
    return render_template("join.html")


# -----------------------------
# PUBLIC GAME STATE
# -----------------------------

@app.route("/api/state")
def public_state():
    update_game_clock()

    result = {
        "round": game["round"],
        "active": game["active"],
        "revealed": game["revealed"],
        "remaining": get_remaining_time(),

        "level": game["current_level"],
        "level_points": LEVEL_POINTS[game["current_level"]],

        "teams": TEAMS,
        "answers_count": len(game["answers"]),

        "answered_teams": [
            answer["team"] for answer in game["answers"]
        ],

        "has_image": game["image_path"] is not None
    }

    if game["revealed"]:
        result["correct_answer"] = game["correct_answer"]

    return jsonify(result)


# -----------------------------
# ADMIN STATE
# -----------------------------

@app.route("/api/admin/state")
def admin_state():
    update_game_clock()

    return jsonify({
        "round": game["round"],
        "active": game["active"],
        "revealed": game["revealed"],
        "scored": game["scored"],

        "remaining": get_remaining_time(),

        "level": game["current_level"],
        "level_points": LEVEL_POINTS[game["current_level"]],

        "correct_answer": game["correct_answer"],

        "teams": TEAMS,
        "answers": game["answers"],

        "method": game["method"],
        "strength": game["strength"],
        "parameter2": game["parameter2"],

        "has_image": game["image_path"] is not None
    })


# -----------------------------
# TEAM REGISTRATION
# -----------------------------

@app.route("/api/register-team", methods=["POST"])
def register_team():
    data = request.get_json() or {}

    team_name = " ".join(
        data.get("team", "").split()
    )

    if not team_name:
        return jsonify({
            "error": "Введите название команды"
        }), 400

    if len(team_name) > 30:
        return jsonify({
            "error": "Название команды должно быть не длиннее 30 символов"
        }), 400

    normalized_name = team_name.casefold()

    for existing_team in TEAMS:
        if existing_team.casefold() == normalized_name:
            return jsonify({
                "error": "Команда с таким названием уже существует"
            }), 400

    TEAMS[team_name] = 0

    return jsonify({
        "status": "success",
        "team": team_name,
        "points": 0
    })


# -----------------------------
# START ROUND WITH IMAGE
# -----------------------------

@app.route("/api/start", methods=["POST"])
def start_round():
    if game["round"] > 0 and not game["revealed"]:
        return jsonify({
            "error": "Сначала завершите предыдущий раунд."
        }), 400

    if "image" not in request.files:
        return jsonify({
            "error": "Выберите изображение"
        }), 400

    image_file = request.files["image"]

    correct_answer = request.form.get(
        "correct_answer", ""
    ).strip()

    method = request.form.get("method", "blur")

    try:
        strength = float(request.form.get("strength", 31))

    except ValueError:
        return jsonify({
            "error": "Проверьте первый параметр обработки"
        }), 400

    parameter2_raw = request.form.get("parameter2", "0")

    if not image_file.filename or not allowed_file(image_file.filename):
        return jsonify({
            "error": "Поддерживаются JPG и PNG"
        }), 400

    if not correct_answer:
        return jsonify({
            "error": "Введите правильный ответ"
        }), 400

    if method not in ["blur", "pixelation", "noise"]:
        return jsonify({
            "error": "Неизвестный метод обработки"
        }), 400

    if method == "blur":
        try:
            parameter2 = float(parameter2_raw)
        except ValueError:
            return jsonify({
                "error": "Некорректное значение Sigma"
            }), 400

        strength = max(1, min(int(strength), 99))

        if strength % 2 == 0:
            strength += 1

        parameter2 = max(0, min(parameter2, 20))

    elif method == "pixelation":
        strength = max(2, min(int(strength), 100))

        if parameter2_raw not in ["nearest", "linear", "cubic"]:
            return jsonify({
                "error": "Некорректный тип интерполяции"
            }), 400

        parameter2 = parameter2_raw

    else:
        strength = max(0, min(strength, 100))

        if parameter2_raw not in ["gaussian", "salt_pepper"]:
            return jsonify({
                "error": "Некорректный тип шума"
            }), 400

        parameter2 = parameter2_raw

    file_bytes = image_file.read()

    image_array = np.frombuffer(
        file_bytes,
        np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        return jsonify({
            "error": "Не удалось прочитать изображение"
        }), 400

    filename = f"{uuid.uuid4().hex}.png"

    image_path = os.path.join(
        UPLOAD_FOLDER,
        filename
    )

    if not cv2.imwrite(image_path, image):
        return jsonify({
            "error": "Не удалось сохранить изображение"
        }), 500

    game["round"] += 1

    game["active"] = True
    game["revealed"] = False
    game["scored"] = False

    game["duration"] = ROUND_DURATION
    game["started_at"] = time.time()
    game["ends_at"] = game["started_at"] + ROUND_DURATION

    game["current_level"] = 1

    game["correct_answer"] = correct_answer
    game["answers"] = []

    game["image_path"] = image_path
    game["method"] = method

    game["strength"] = strength
    game["parameter2"] = parameter2

    return jsonify({
        "status": "success",
        "duration": ROUND_DURATION
    })

# -----------------------------
# PREVIEW IMAGE
# -----------------------------

@app.route("/api/preview", methods=["POST"])
def preview_image():
    if "image" not in request.files:
        return jsonify({"error": "Изображение не выбрано"}), 400

    file = request.files["image"]

    image_bytes = np.frombuffer(file.read(), np.uint8)
    image = cv2.imdecode(image_bytes, cv2.IMREAD_COLOR)

    if image is None:
        return jsonify({"error": "Не удалось открыть изображение"}), 400

    method = request.form.get("method", "blur")

    try:
        strength = float(request.form.get("strength", 31))
        parameter2 = request.form.get("parameter2", "0")

        if method == "blur":
            strength = max(1, min(99, int(round(strength))))

            if strength % 2 == 0:
                strength += 1

            sigma = max(0.0, min(20.0, float(parameter2)))

            processed = apply_blur(
                image,
                strength,
                sigma
            )

        elif method == "pixelation":
            pixel_size = max(2, min(100, int(round(strength))))

            if parameter2 not in ["nearest", "linear", "cubic"]:
                return jsonify({"error": "Неверный тип интерполяции"}), 400

            processed = apply_pixelation(
                image,
                pixel_size,
                parameter2
            )

        elif method == "noise":
            intensity = max(0.0, min(100.0, strength))

            if parameter2 not in ["gaussian", "salt_pepper"]:
                return jsonify({"error": "Неверный тип шума"}), 400

            processed = apply_noise(
                image,
                intensity,
                parameter2
            )

        else:
            return jsonify({"error": "Неизвестный метод обработки"}), 400

        success, encoded = cv2.imencode(".png", processed)

        if not success:
            return jsonify({"error": "Не удалось создать изображение"}), 500

        return send_file(
            io.BytesIO(encoded.tobytes()),
            mimetype="image/png"
        )

    except Exception as error:
        app.logger.exception("PREVIEW ERROR")

        return jsonify({
            "error": str(error)
        }), 500


# -----------------------------
# IMAGE FOR PROJECTOR
# -----------------------------


@app.route("/api/image")
def get_game_image():
    update_game_clock()

    if not game["image_path"]:
        return jsonify({
            "error": "Изображение не загружено"
        }), 404

    image = cv2.imread(game["image_path"])

    if image is None:
        return jsonify({
            "error": "Не удалось открыть исходное изображение"
        }), 404

    try:
        if not game["revealed"]:
            image = process_image(image)

        if image is None:
            raise ValueError("Алгоритм вернул пустое изображение")

        success, encoded = cv2.imencode(".png", image)

        if not success:
            raise ValueError("Не удалось закодировать изображение в PNG")

        return send_file(
            io.BytesIO(encoded.tobytes()),
            mimetype="image/png"
        )

    except Exception as error:
        app.logger.exception("IMAGE PROCESSING ERROR")

        return jsonify({
            "error": str(error)
        }), 500


# -----------------------------
# TEAM SUBMITS ANSWER
# -----------------------------

@app.route("/api/submit", methods=["POST"])
def submit_answer():
    update_game_clock()

    data = request.get_json() or {}

    team = data.get("team", "")
    answer = data.get("answer", "").strip()

    if not game["active"]:
        return jsonify({
            "error": "Раунд не активен"
        }), 400

    if team not in TEAMS:
        return jsonify({
            "error": "Неизвестная команда"
        }), 400

    if not answer:
        return jsonify({
            "error": "Введите ответ"
        }), 400

    already_answered = any(
        item["team"] == team
        for item in game["answers"]
    )

    if already_answered:
        return jsonify({
            "error": "Команда уже отправила ответ"
        }), 400

    level = game["current_level"]
    points_for_correct = LEVEL_POINTS[level]

    game["answers"].append({
        "id": str(uuid.uuid4()),

        "team": team,
        "answer": answer,

        "submitted_at": time.time(),

        "level": level,
        "points_for_correct": points_for_correct,

        "points": None,
        "correct": None,
        "awarded": False
    })

    return jsonify({
        "status": "success",
        "message": "Ответ принят!",
        "level": level,
        "points_for_correct": points_for_correct
    })


# -----------------------------
# REVEAL AND SCORE ROUND
# -----------------------------

@app.route("/api/reveal", methods=["POST"])
def reveal():
    if game["round"] == 0:
        return jsonify({
            "error": "Ещё не было запущено ни одного раунда"
        }), 400

    update_game_clock()
    finish_round()

    return jsonify({
        "status": "success",
        "message": "Раунд завершён, результаты подсчитаны."
    })


# -----------------------------
# QR CODE
# -----------------------------

@app.route("/api/qr")
def qr_code():
    ip = get_local_ip()

    url = f"http://{ip}:5000/join"

    return jsonify({
        "url": url,
        "qr": generate_qr(url)
    })


# -----------------------------
# RUN SERVER
# -----------------------------

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
