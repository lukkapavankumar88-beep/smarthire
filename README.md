# 🎯 SmartHire – Recruitment Management System

A full-stack recruitment management web application built with **Python, Flask, SQLite, and Bootstrap 5**. SmartHire connects job-seeking **Candidates** with **Recruiters**, featuring automatic resume parsing and an intelligent keyword-based resume-to-job match score — all without any paid APIs.

This project was built as a learning portfolio project, demonstrating real-world full-stack development practices including MVC architecture, Flask Blueprints, SQLAlchemy ORM, role-based authentication, file handling, and data visualization.

---

## 📸 Screenshots

> Add screenshots of your running application here after you launch it locally.

| Page | Screenshot |
|---|---|
| Landing Page | `screenshots/home.png` |
| Job Listings | `screenshots/jobs.png` |
| Candidate Dashboard | `screenshots/candidate_dashboard.png` |
| Recruiter Dashboard | `screenshots/recruiter_dashboard.png` |
| Admin Dashboard | `screenshots/admin_dashboard.png` |
| Resume Match Score | `screenshots/match_score.png` |

---

## ✨ Features

### 👤 Candidate
- Register & login with secure password hashing
- Edit profile (skills, bio, education, links)
- Upload resume (PDF) with automatic parsing of name, email, phone, and skills
- Manage multiple resumes and set a primary resume
- Browse and search/filter available jobs
- Apply for jobs with an instant resume-to-job match score
- Track application status (Pending / Reviewed / Shortlisted / Rejected)
- Personal dashboard with application statistics and charts

### 🏢 Recruiter
- Register & login with company profile
- Create, edit, delete, and activate/deactivate job postings
- View all applicants per job, filterable by status
- Update applicant status with internal notes
- Download candidate resumes (PDF)
- Recruiter dashboard with job & applicant statistics

### 🛡️ Admin
- Centralized dashboard with platform-wide statistics
- Manage all users (activate/deactivate/delete, search & filter by role)
- Manage all job postings (activate/deactivate/delete, search)
- Visual charts: monthly application trends & status breakdown (Chart.js)

### 🤖 Resume Intelligence (No Paid APIs)
- **Resume Parsing** — extracts candidate name, email, phone, and skills from PDF using `pdfplumber` / `PyPDF2`
- **Match Score Engine** — keyword-matching algorithm compares candidate skills against job requirements and returns a match percentage, matching skills, and missing skills

### 🎨 UI / UX
- Fully responsive design (Bootstrap 5 + custom CSS)
- Clean modern interface with a distinctive indigo/amber visual identity
- Flash messages, form validation, custom 404/403/500 error pages
- Pagination on job listings, applicant lists, and admin tables

---

## 🛠️ Technologies Used

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask, Flask Blueprints |
| ORM / Database | SQLAlchemy, SQLite |
| Frontend | HTML5, CSS3, Bootstrap 5, JavaScript (Vanilla) |
| Templating | Jinja2 |
| Resume Parsing | pdfplumber, PyPDF2 |
| Charts | Chart.js |
| Auth | Flask Sessions, Werkzeug password hashing |
| Icons / Fonts | Bootstrap Icons, Google Fonts (Inter, Plus Jakarta Sans) |

---

## 📁 Folder Structure

```
SmartHire/
│
├── app.py                     # Application factory & entry point
├── config.py                  # App configuration
├── requirements.txt           # Python dependencies
├── README.md                  # This file
│
├── database/
│   └── smarthire.db           # SQLite database (auto-created)
│
├── models/
│   ├── __init__.py
│   └── models.py               # SQLAlchemy models (User, Candidate, Recruiter, Job, Resume, Application)
│
├── routes/
│   ├── __init__.py
│   ├── auth.py                 # Register, login, logout
│   ├── main.py                 # Public job board, landing page
│   ├── candidate.py            # Candidate dashboard, profile, resume, applications
│   ├── recruiter.py            # Recruiter dashboard, job CRUD, applicant management
│   └── admin.py                # Admin dashboard, user/job management
│
├── templates/
│   ├── base.html                # Master layout (navbar, footer, flash messages)
│   ├── main/                    # Landing page, job listings, job detail
│   ├── auth/                    # Login, register
│   ├── candidate/                # Candidate dashboard & sub-pages
│   ├── recruiter/                # Recruiter dashboard & sub-pages
│   ├── admin/                    # Admin dashboard & sub-pages
│   └── errors/                   # 404, 403, 500 pages
│
├── static/
│   ├── css/style.css            # Custom design system
│   ├── js/main.js               # Global JS (flash auto-dismiss, tooltips)
│   └── images/                  # Static images
│
├── uploads/                     # Uploaded resume PDFs (auto-created)
│
└── utils/
    ├── __init__.py
    ├── resume_parser.py         # PDF text extraction & field parsing
    ├── match_score.py           # Keyword-matching score engine
    ├── helpers.py                # Auth decorator, file helpers, badges
    └── seed_data.py               # Sample data seeder
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.9 or higher
- pip

### Steps

1. **Clone or download the project**, then navigate into it:
   ```bash
   cd SmartHire
   ```

2. **(Recommended) Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate      # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

   On first run, SmartHire automatically:
   - Creates the SQLite database and all required tables
   - Seeds sample data (1 admin, 2 recruiters, 5 candidates, 8 jobs, 9 applications)

5. **Open your browser** and visit:
   ```
   http://localhost:5000
   ```

### 🔑 Demo Accounts

| Role | Email | Password |
|---|---|---|
| Admin | admin@smarthire.com | Admin@123 |
| Recruiter | hr@techcorp.com | Recruiter@123 |
| Recruiter | recruit@infosys.com | Recruiter@123 |
| Candidate | arjun@gmail.com | Candidate@123 |
| Candidate | priya@gmail.com | Candidate@123 |
| Candidate | kiran@gmail.com | Candidate@123 |
| Candidate | ananya@gmail.com | Candidate@123 |
| Candidate | rohan@gmail.com | Candidate@123 |

---

## 🧠 How the Match Score Works

1. When a candidate applies for a job, SmartHire extracts the job's `skills_required` list.
2. It compares those skills against the candidate's resume text (parsed PDF) and their profile's skill list.
3. Each required skill is checked via word-boundary regex matching against the resume content.
4. The match percentage = `(matched skills / total required skills) × 100`.
5. Matching and missing skills are stored with the application and displayed to both the candidate and recruiter.

This entire process uses **only built-in Python string/regex operations** — no external AI APIs, keeping the project fully free to run.

---

## 🔮 Future Enhancements

- Email notifications on application status changes
- In-app messaging between recruiters and candidates
- Advanced NLP-based resume parsing (spaCy / NLTK) for better accuracy
- Resume builder / template generator for candidates
- Interview scheduling calendar integration
- Export applicant data to CSV/Excel for recruiters
- Multi-resume comparison and ranking for recruiters
- Job recommendation engine based on candidate skill profile
- Two-factor authentication
- Deploy to production (Gunicorn + Nginx + PostgreSQL)

---

## 📝 License

This project was built for educational purposes as part of a Python Full Stack Development learning journey. Feel free to use it as a portfolio project or starting point for your own recruitment platform.

---

**Built with ❤️ using Python & Flask**
