from flask import Flask, render_template, request, jsonify
from chatbot import bot_response, calculate_bmi

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json() or {}
    message = data.get('message', '')
    return jsonify({'reply': bot_response(message)})

@app.route('/bmi', methods=['POST'])
def bmi():
    data = request.get_json() or {}
    try:
        height = float(data.get('height', 0))
        weight = float(data.get('weight', 0))
        result = calculate_bmi(height, weight)
        return jsonify(result)
    except (TypeError, ValueError):
        return jsonify({'error': 'Please enter valid height and weight.'}), 400

if __name__ == '__main__':
    app.run(debug=True)
