import os
import json
import random
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder='static')
CORS(app)

# https://commons.wikimedia.org/wiki/Category:Quality_images_of_people_by_country
#LOCAL_IMAGES_DIR = '.static/images'
#DATA_FILE = 'data.json'
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOCAL_IMAGES_DIR = os.path.join(BASE_DIR, 'static', 'images')
DATA_FILE = os.path.join(BASE_DIR, 'data.json')

def get_image_url(path):
    return f"/images/{path}"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {"ethnicities": [], "images": []}

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

@app.route('/images/<path:filename>')
def serve_image(filename):
    return send_from_directory(LOCAL_IMAGES_DIR, filename)

@app.route('/api/game/question', methods=['GET'])
def get_question():
    data = load_data()

    if not data['images'] or not data['ethnicities']:
        return jsonify({"error": "No data available. Please add images and ethnicities first."}), 404

    image = random.choice(data['images'])
    correct_ethnicity = image['ethnicity'].replace("_", " ").title()
    correct_index = image['order']

    if correct_index < 0 or correct_index >= len(data['ethnicities']):
        return jsonify({"error": "Invalid order value in data. Please check your data.json configuration."}), 400

    options = []
    options.append({
        "label": correct_ethnicity,
        "is_correct": True
    })

    if len(data['ethnicities']) > 1:
        if correct_index == 0:
            neighbor_index = 1
        elif correct_index == len(data['ethnicities']) - 1:
            neighbor_index = len(data['ethnicities']) - 2
        else:
            offset = random.choice([-1, 1])
            neighbor_index = correct_index + offset

        neighbor = data['ethnicities'][neighbor_index].replace("_", " ").title()
        options.append({
            "label": neighbor,
            "is_correct": False
        })

    random.shuffle(options)

    return jsonify({
        "image_url": get_image_url(image['path']),
        "options": options,
        "correct_answer": correct_ethnicity
    })

@app.route('/api/data', methods=['GET'])
def get_data():
    data = load_data()
    return jsonify(data)

@app.route('/api/data', methods=['POST'])
def update_data():
    data = request.json
    save_data(data)
    return jsonify({"success": True})

if __name__ == '__main__':
    os.makedirs(LOCAL_IMAGES_DIR, exist_ok=True)
    os.makedirs('static', exist_ok=True)

    app.run(host='0.0.0.0', port=5000, debug=False)
