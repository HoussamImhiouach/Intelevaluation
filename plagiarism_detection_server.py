from flask import Flask, jsonify
from threading import Timer

app = Flask(__name__)

# Simuler l'état de plagiat
is_plagiarism_detected = False

def detect_plagiarism():
    global is_plagiarism_detected
    is_plagiarism_detected = not is_plagiarism_detected  # Alterne l'état pour simuler une détection
    Timer(30, detect_plagiarism).start()  # Appelle cette fonction toutes les 5 secondes

@app.route('/check_plagiarism', methods=['GET'])
def check_plagiarism():
    return jsonify({"plagiarism_detected": is_plagiarism_detected})

if __name__ == "_main_":
    detect_plagiarism()  # Démarre la simulation de détection
    app.run(port=5000)