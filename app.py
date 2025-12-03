from flask import Flask, render_template, Response, jsonify
import cv2
import ollama

app = Flask(__name__)

camera = cv2.VideoCapture(0)
feedback = ""

def gen_frames():
    while True:
        success, frame = camera.read()
        if not success:
            break
        else:
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/capture', methods=['POST'])
def capture():
    global feedback
    success, frame = camera.read()
    if success:
        cv2.imwrite('captured_image.jpg', frame)
        try:
            response = ollama.chat(
                model='llava',
                messages=[
                    {
                        'role': 'user',
                        'content': 'Analyze this outfit photo in detail and provide personalized style feedback as a friendly fashion advisor. Structure your response into clear sections: 1. Overall Impression (a brief summary with a style rating out of 10), 2. Color and Pattern Analysis (how they work together and suit the wearer), 3. Fit and Silhouette (how it flatters the body), 4. Accessories and Details (what enhances or detracts), 5. Suggestions for Enhancement (2-3 constructive, positive ideas for improvement). Be encouraging, specific, and tie advice to potential occasions. Keep the entire response concise (under 300 words) and focused on the image.',
                        'images': ['captured_image.jpg']
                    }
                ]
            )
            feedback = response['message']['content']
        except Exception as e:
            feedback = f"Error: {e}"
    return jsonify({'status': 'captured'})

@app.route('/get_feedback')
def get_feedback():
    return jsonify({'feedback': feedback})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)