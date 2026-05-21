# app.py - Add this to your project folder
from flask import Flask, jsonify
from flask_cors import CORS
import subprocess
import os

app = Flask(__name__)
CORS(app)

processes = {}


@app.route('/start/<exercise>', methods=['POST'])
def start_exercise(exercise):
    scripts = {
        'pushup': 'pushupCounter.py',
        'squat': 'SquatCounter.py',
        'bicep': 'bicepcurlcounter.py'
    }

    if exercise in scripts:
        script = scripts[exercise]
        if os.path.exists(script):
            # Kill existing process if running
            if exercise in processes:
                processes[exercise].terminate()

            # Start new process
            processes[exercise] = subprocess.Popen(['python', script])
            return jsonify({'status': 'success', 'message': f'Started {script}'})

    return jsonify({'status': 'error', 'message': 'Script not found'})


if __name__ == '__main__':
    app.run(port=5000, debug=True)