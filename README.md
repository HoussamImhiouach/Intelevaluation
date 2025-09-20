# Intelevaluation — Streamlit + Snowflake Online Exam Platform

Intelevaluation is a role-based exam management platform built with **Streamlit** and **Snowflake**.  
It provides professors with tools to manage classes, create exams, and visualize them on a calendar timeline, while students can enroll in classes, take exams, and view upcoming tests.  
All users, classes, exams, and results are securely stored in Snowflake.

---

## ✨ Features

### 🔑 Authentication
- User registration and login with **role selection** (Professor / Student).
- Enforces `@teccart.com` domain for student email addresses.
- Supports optional **photo upload** (via webcam or file) and **voice upload** (stored as base64 in the database).

### 👨‍🏫 Professor Module
- Create and manage classes.
- Add and remove students from classes.
- Create exams (QCM or Essay) with title, description, points, and associated class.
- Add QCM questions with choices, correct answers, and points.
- Schedule exams with start and end times.
- Visualize upcoming exams on an **interactive calendar timeline** (Plotly).

### 👩‍🎓 Student Module
- Enroll and unenroll from available classes.
- View current enrollments.
- See upcoming exams in a **calendar view**.
- Take QCM exams through Streamlit forms.
- Get automatic scoring; results are saved in Snowflake.

### 🗄️ Snowflake Integration
- All data (users, classes, exams, questions, results) is stored in Snowflake tables.
- Database connection is handled via environment variables for security.

---

## 🧱 Architecture Overview

- **Frontend**: Streamlit (UI components, session state, webcam/photo capture).
- **Database**: Snowflake (`snowflake-connector-python`).
- **Visualization**: Plotly for professor exam timeline; Streamlit tables for student calendar.
- **Project Modules**:
  - `app.py` → Entry point, login/signup handling, routes users based on role.
  - `signup.py` → Registration logic, inserts users and login data into Snowflake.
  - `connect.py` → Manages Snowflake connection and common DB operations.
  - `professor_module.py` → Class management, exam creation, and calendar timeline.
  - `student_module.py` → Enrollment management, exam-taking interface, student calendar.
  - `encoding.py` → Handles encoding of photo and voice uploads.

---

## 📂 Project Structure

```
intelevaluation/
├─ app.py
├─ signup.py
├─ connect.py
├─ professor_module.py
├─ student_module.py
├─ encoding.py
├─ requirements.txt
├─ .env.example
├─ .gitignore
└─ README.md
```

---

## ⚙️ Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/HoussamImhiouach/Intelevaluation.git
cd Intelevaluation
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate   # Linux / macOS
venv\Scriptsctivate      # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Copy `.env.example` to `.env` and update it with your **Snowflake credentials**:

```
SNOWFLAKE_USER=your_user
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_ACCOUNT=your_account_subdomain
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_DATABASE=EXAM_SYSTEM
SNOWFLAKE_SCHEMA=ONLINE_EXAM_SCHEMA
```

> ⚠️ Never commit your `.env` file to GitHub.

### 5. Run the application
```bash
streamlit run app.py
```

The app will start at **http://localhost:8501**.

---

## 🧪 How It Works

1. **Sign Up**  
   - User selects role (Professor or Student).  
   - Fills in required details.  
   - Optional: uploads photo (via webcam/file) and a voice recording.  
   - Account is created and stored in Snowflake.

2. **Login**  
   - Credentials validated against Snowflake.  
   - User is redirected to their respective dashboard.

3. **Professor Workflow**  
   - Create and manage classes.  
   - Add students to classes.  
   - Create and schedule exams (QCM/Essay).  
   - Add questions and assign points.  
   - Visualize exams in a Plotly timeline calendar.

4. **Student Workflow**  
   - Enroll in classes and view current enrollments.  
   - See upcoming exams in a calendar view.  
   - Take QCM exams inside the app.  
   - Receive automatic scoring; results stored in Snowflake.

---

## 📊 Example Workflows

- **Professor**:
  - Create a new class called `AI Development`.
  - Add enrolled students.
  - Create a QCM exam: "Intro to FastAPI".
  - Add 10 multiple-choice questions.
  - Schedule the exam for next week.
  - View it on the timeline.

- **Student**:
  - Log in with Teccart email.
  - Enroll in `AI Development`.
  - See upcoming exam in calendar.
  - Take the "Intro to FastAPI" exam when available.
  - Get score saved instantly.

---

## 🛡️ Security Notes

- Environment variables are required (`.env` file).
- Passwords should be hashed before storage.
- Always use parameterized queries when working with SQL.

---

## 📄 License

This project is licensed under the MIT License.
