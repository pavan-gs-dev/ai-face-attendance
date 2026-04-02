# AI Face Attendance System

An AI-based Face Attendance System built using Python, Flask, OpenCV, and Face Recognition.
This system detects faces from a camera, matches them with known faces, and automatically marks attendance.

## 🚀 Features

* Face detection using OpenCV
* Face recognition using face_recognition library
* Automatic attendance marking
* Attendance stored in CSV file
* Web interface using Flask
* Register new users with face images
* View registered users
* Simple and clean UI

## 🛠️ Technologies Used

* Python
* Flask
* OpenCV
* face_recognition
* NumPy
* Pandas
* HTML / CSS
* JavaScript

## 📁 Project Structure

```
ai_faceattendance/
│
├── known_faces/
├── static/
│   └── css/
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── attendance.html
│
├── attendance.csv
├── app.py
├── credentials.json
├── .gitignore
└── README.md
```

## ⚙️ Installation

1. Clone the repository

```
git clone https://github.com/yourusername/ai-face-attendance.git
```

2. Go to project folder

```
cd ai-face-attendance
```

3. Install dependencies

```
pip install flask opencv-python face_recognition numpy pandas
```

4. Run the application

```
python app.py
```

5. Open in browser

```
http://127.0.0.1:5000
```

## 📸 How It Works

1. Register a new user with face image
2. System stores face encoding
3. Start attendance camera
4. Face is detected and matched
5. Attendance automatically saved to CSV file

## 📄 Attendance Format

```
Name, Date, Time
John, 2026-03-25, 09:30:21
```

## 🔒 Note

Make sure you have a webcam connected for face detection and attendance marking.

## 👨‍💻 Author

Developed by Pavan Kumar G S
