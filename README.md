# InternFinder – Student Internship Recommendation System

## 📌 Project Overview

**InternFinder** is a web-based internship recommendation platform developed to help students find suitable internship opportunities based on their skills and interests.

The system recommends internships by comparing student skills with the required skills of available internships. It also allows students to apply for internships and track their application status.

An admin panel is provided to manage students, internships, and applications.

## 🎯 Problem Statement

Many students face difficulties finding internships that match their skills and career interests. Searching manually across different platforms takes time and makes it difficult to identify suitable opportunities.

InternFinder aims to solve this problem by providing a centralized platform with skill-based internship recommendations.

## 🎯 Objectives

- To provide a platform for students to find internships.
- To recommend internships based on student skills.
- To calculate skill-matching percentages.
- To allow students to apply for internships online.
- To help students track their applications.
- To provide an admin panel for managing internship information.

## ✨ Main Features

### 👨‍🎓 Student Module
- Student Registration and Login
- Student Dashboard
- Profile Management
- Update Skills
- View Available Internships
- Automatic Skill-Based Recommendations
- Internship Matching Percentage
- Apply for Internships
- View Applied Internships
- Track Application Status

### 👨‍💼 Admin Module
- Admin Login
- Admin Dashboard
- Manage Students
- Manage Internships
- Manage Student Applications
- View Application Details

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| HTML | Frontend Structure |
| CSS | Website Design |
| JavaScript | Frontend Functionality |
| Python | Backend Programming |
| Flask | Web Framework |
| MySQL | Database |
| Git & GitHub | Version Control |

## 📂 Project Structure

```text
InternFinder/
│
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── matching.py
│   ├── create_admin.py
│   └── .env
│
├── database/
│   └── schema.sql
│
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── internships.html
│   ├── my-applications.html
│   ├── admin-login.html
│   └── CSS and JavaScript files
│
└── requirements.txt
```

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/abhishekabhi60697-alt/InternFinder.git
```

### Step 2: Open the Project

```bash
cd InternFinder
```

### Step 3: Install Required Packages

```bash
pip install -r requirements.txt
```

### Step 4: Configure MySQL Database

1. Start MySQL Server.
2. Create the database named `internship_finder`.
3. Execute the SQL commands from `database/schema.sql`.
4. Configure your database credentials in the backend configuration.

### Step 5: Run the Application

Open the VS Code terminal:

```bash
cd backend
```

Run:

```bash
python app.py
```

### Step 6: Open the Website

**Student Website:**

http://127.0.0.1:5000/

**Admin Login:**

http://127.0.0.1:5000/admin-login

## 🔍 How the Recommendation System Works

1. Students register and create their profiles.
2. Students add their technical skills.
3. The system compares student skills with internship requirements.
4. A matching percentage is calculated.
5. Suitable internships are recommended to students.
6. Students can apply for recommended internships.

## 🔮 Future Enhancements

- AI-based internship recommendations.
- Resume-based skill extraction.
- Email notifications for application updates.
- Internship search and filtering.
- Online internship application tracking.

## 👨‍💻 Developer

**Name:** ABHISHEK

**Project Name:** InternFinder – Student Internship Recommendation System

**GitHub:** https://github.com/abhishekabhi60697-alt

## 📜 License

This project is developed for educational and academic purposes.

---

**InternFinder – Find the Right Internship, Build the Right Career!** 🚀
