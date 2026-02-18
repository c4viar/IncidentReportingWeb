from flask import Flask, request, jsonify, render_template
import sqlite3
import os
import datetime

app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 1. Database Setup (SQLite)
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS detections 
                 (id INTEGER PRIMARY KEY, timestamp TEXT, image_path TEXT)''')
    conn.commit()
    conn.close()

init_db()

# 2. The Website Route
@app.route('/')
def index():
    return render_template('index.html')

# 3. The "Upload" API (Camera sends data here)
@app.route('/upload', methods=['POST'])
def upload_detection():
    if 'image' not in request.files:
        return "No image", 400
    
    file = request.files['image']
    filename = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".jpg"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    # Log to Database
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO detections (timestamp, image_path) VALUES (?, ?)", 
              (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), filepath))
    conn.commit()
    conn.close()

    print(f"✅ Saved: {filename}")
    return "Success", 200

# 4. The Data API (Website fetches data here)
@app.route('/api/data')
def get_data():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM detections ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    
    # Convert to JSON
    data = [{'id': r[0], 'timestamp': r[1], 'image': r[2]} for r in rows]
    return jsonify(data)

if __name__ == '__main__':
    # host='0.0.0.0' allows other devices on WiFi to see it
    app.run(debug=True, host='0.0.0.0', port=5000)