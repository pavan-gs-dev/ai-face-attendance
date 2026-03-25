from flask import Flask, render_template, request, redirect, url_for, session, Response, jsonify
import os
import json
import base64
from datetime import datetime
import pandas as pd
import cv2
import face_recognition
import numpy as np

app = Flask(__name__)
app.secret_key = 'supersecretkey'

CREDENTIALS_FILE = 'credentials.json'


def load_credentials():
    if not os.path.exists(CREDENTIALS_FILE):
        with open(CREDENTIALS_FILE, 'w') as f:
            json.dump({"username": "admin", "password": "admin"}, f)
    with open(CREDENTIALS_FILE, 'r') as f:
        creds = json.load(f)
    return creds["username"], creds["password"]


def save_credentials(username, password):
    with open(CREDENTIALS_FILE, 'w') as f:
        json.dump({"username": username, "password": password}, f)


ADMIN_USERNAME, ADMIN_PASSWORD = load_credentials()

# ======== FACE DATA =========
known_encodings = []
known_names = []
marked_today = []


def load_known_faces():
    global known_encodings, known_names
    known_encodings = []
    known_names = []
    for filename in os.listdir("known_faces"):
        print(f"🔄 Loading {filename}")
        if filename.endswith(('.jpg', '.jpeg', '.png')):
            path = os.path.join("known_faces", filename)
            image = face_recognition.load_image_file(path)
            encodings = face_recognition.face_encodings(image)
            if encodings:
                known_encodings.append(encodings[0])
                known_names.append(os.path.splitext(filename)[0])
                print(f"✅ Encoding added for {filename}")
            else:
                print(f"❌ No face encoding found in {filename}")



@app.route('/', methods=['GET', 'POST'])
def login():
    global ADMIN_USERNAME, ADMIN_PASSWORD
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']
        if user == ADMIN_USERNAME and pwd == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect(url_for('dashboard', login='success'))
        else:
            return render_template('login.html', message='Invalid credentials')
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    if 'admin' not in session:
        return redirect(url_for('login'))
    login_flag = request.args.get('login')
    return render_template('index.html', login_flag=login_flag)


@app.route('/registered_users', methods=['GET', 'POST'])
def registered_users():
    if 'admin' not in session:
        return redirect(url_for('login'))
    persons = [f.split('.')[0] for f in os.listdir('known_faces') if f.endswith(('jpg', 'jpeg', 'png'))]
    search_query = ''
    if request.method == 'POST':
        search_query = request.form.get('search', '').strip()
        persons = [p for p in persons if search_query.lower() in p.lower()]
    return render_template('registered_users.html', persons=persons, search_query=search_query)

@app.route('/delete_person/<name>')
def delete_person(name):
    if 'admin' not in session:
        return redirect(url_for('login'))
    
    filepath = os.path.join('known_faces', f"{name}.jpg")
    if os.path.exists(filepath):
        os.remove(filepath)
    return redirect(url_for('registered_users'))



@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'admin' not in session:
        return redirect(url_for('login'))
    message = ''
    if request.method == 'POST':
        name = request.form['name'].strip().replace(' ', '_').lower()
        mode = request.form.get('mode')
        filename = os.path.join('known_faces', f"{name}.jpg")

        if os.path.exists(filename):
            message = "Person already registered!"
        else:
            if mode == 'capture':
                data_url = request.form['captured_image']
                if data_url:
                    header, encoded = data_url.split(",")
                    with open(filename, "wb") as f:
                        f.write(base64.b64decode(encoded))
                    message = "Face registered via webcam!"
            elif mode == 'upload':
                image = request.files['image']
                if image:
                    image.save(filename)
                    message = "Face registered via upload!"
        load_known_faces()
    return render_template('register.html', message=message)


@app.route('/settings', methods=['GET', 'POST'])
def settings():
    global ADMIN_USERNAME, ADMIN_PASSWORD
    if 'admin' not in session:
        return redirect(url_for('login'))
    message = ''
    error = ''
    verified = session.get('verified', False)

    if request.method == 'POST':
        if not verified:
            curr_user = request.form['current_username']
            curr_pass = request.form['current_password']
            if curr_user == ADMIN_USERNAME and curr_pass == ADMIN_PASSWORD:
                session['verified'] = True
                verified = True
            else:
                error = 'Invalid current credentials!'
        else:
            new_user = request.form['new_username']
            new_pass = request.form['new_password']
            ADMIN_USERNAME = new_user
            ADMIN_PASSWORD = new_pass
            save_credentials(new_user, new_pass)
            session.pop('verified', None)
            message = 'Credentials updated successfully!'

    return render_template('settings.html', username=ADMIN_USERNAME, password=ADMIN_PASSWORD,
                           verified=verified, message=message, error=error)


@app.route('/logout')
def logout():
    session.pop('admin', None)
    session.pop('verified', None)
    return redirect(url_for('login'))


@app.route('/attendance')
def attendance():
    if 'admin' not in session:
        return redirect(url_for('login'))

    try:
        if os.path.exists("attendance.csv") and os.path.getsize("attendance.csv") > 0:
            df = pd.read_csv("attendance.csv")
        else:
            # Create file with headers if it's empty
            df = pd.DataFrame(columns=["Name", "Time", "Date"])
            df.to_csv("attendance.csv", index=False)
    except Exception as e:
        print(f"⚠️ Error loading attendance: {e}")
        df = pd.DataFrame(columns=["Name", "Time", "Date"])

    return render_template('attendance.html', tables=[df.to_html(index=False, classes='data')], titles=df.columns.values)


@app.route('/mark_attendance_api')
def mark_attendance_api():
    if 'admin' not in session:
        return redirect(url_for('login'))
    return render_template('mark_attendance_api.html')


@app.route('/api/recognize', methods=['POST'])
def recognize_face():
    print("📸 Received image for recognition")
    data = request.get_json()
    image_data = data.get('image')
    header, encoded = image_data.split(',')
    img_bytes = base64.b64decode(encoded)
    nparr = np.frombuffer(img_bytes, np.uint8)
    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    face_encodings = face_recognition.face_encodings(rgb)

    print("👥 Known names:", known_names)
    print("🧠 Total known encodings:", len(known_encodings))
    print("📷 Face encodings in uploaded frame:", len(face_encodings))

    if not face_encodings:
        return jsonify({'status': 'fail', 'message': 'No face detected'})

    name = "Unknown"
    matches = face_recognition.compare_faces(known_encodings, face_encodings[0])
    face_distances = face_recognition.face_distance(known_encodings, face_encodings[0])
    best_match_index = np.argmin(face_distances)

    if matches[best_match_index]:
        name = known_names[best_match_index]
        today = datetime.now().strftime("%Y-%m-%d")
        df = pd.read_csv("attendance.csv") if os.path.exists("attendance.csv") else pd.DataFrame(columns=["Name", "Time", "Date"])
        if not ((df['Name'] == name) & (df['Date'] == today)).any():
            now = datetime.now()
            time = now.strftime("%H:%M:%S")
            date = now.strftime("%Y-%m-%d")
            df = pd.concat([df, pd.DataFrame([[name, time, date]], columns=["Name", "Time", "Date"])]).reset_index(drop=True)
            df.to_csv("attendance.csv", index=False)
            print(f"✅ Attendance marked for {name}")
            return jsonify({'status': 'success', 'message': f'Attendance marked for {name}'})
        else:
            print(f"ℹ️ Already marked today for {name}")
            return jsonify({'status': 'info', 'message': f'Attendance already marked for {name}'})
    else:
        return jsonify({'status': 'fail', 'message': 'Face not recognized'})


if __name__ == '__main__':
    load_known_faces()
    app.run(debug=True)
