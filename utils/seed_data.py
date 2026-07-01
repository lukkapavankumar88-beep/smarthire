"""
Seeds the database with sample data:
  - 1 Admin
  - 2 Recruiters
  - 5 Candidates
  - 8 Sample Jobs
  - Sample Applications
"""

from datetime import datetime, timedelta
from models.models import db, User, Candidate, Recruiter, Job, Application


def seed_database():
    """Populate the database with demo data if it is empty."""

    # Only seed if no users exist yet
    if User.query.count() > 0:
        return

    print("🌱  Seeding sample data...")

    # ----------------------------------------------------------
    # Admin
    # ----------------------------------------------------------
    admin = User(username='admin', email='admin@smarthire.com', role='admin')
    admin.set_password('Admin@123')
    db.session.add(admin)

    # ----------------------------------------------------------
    # Recruiters
    # ----------------------------------------------------------
    recruiter_data = [
        {
            'username': 'techcorp_hr', 'email': 'hr@techcorp.com',
            'full_name': 'Sarah Johnson', 'company': 'TechCorp Solutions',
            'website': 'https://techcorp.com', 'location': 'Hyderabad, India',
            'description': 'Leading software services company with 500+ employees.',
        },
        {
            'username': 'infosys_recruit', 'email': 'recruit@infosys.com',
            'full_name': 'Rahul Sharma', 'company': 'Infosys Limited',
            'website': 'https://infosys.com', 'location': 'Bengaluru, India',
            'description': 'Global IT services and consulting company.',
        },
    ]

    recruiters = []
    for rd in recruiter_data:
        u = User(username=rd['username'], email=rd['email'], role='recruiter')
        u.set_password('Recruiter@123')
        db.session.add(u)
        db.session.flush()  # get id

        r = Recruiter(
            user_id=u.id,
            full_name=rd['full_name'],
            company_name=rd['company'],
            company_website=rd['website'],
            location=rd['location'],
            company_description=rd['description'],
        )
        db.session.add(r)
        db.session.flush()
        recruiters.append(r)

    # ----------------------------------------------------------
    # Candidates
    # ----------------------------------------------------------
    candidate_data = [
        {
            'username': 'arjun_dev', 'email': 'arjun@gmail.com',
            'full_name': 'Arjun Reddy', 'phone': '+91-9876543210',
            'location': 'Hyderabad', 'skills': 'Python, Django, Flask, SQL, Git',
            'experience': 1, 'education': 'B.Tech CSE, JNTU 2024',
            'bio': 'Fresher Python developer passionate about building web apps.',
        },
        {
            'username': 'priya_fullstack', 'email': 'priya@gmail.com',
            'full_name': 'Priya Sharma', 'phone': '+91-9123456789',
            'location': 'Pune', 'skills': 'React, Node.js, JavaScript, MongoDB, CSS',
            'experience': 2, 'education': 'B.E. IT, Pune University 2023',
            'bio': 'Full-stack developer with a love for clean UI.',
        },
        {
            'username': 'kiran_data', 'email': 'kiran@gmail.com',
            'full_name': 'Kiran Kumar', 'phone': '+91-9988776655',
            'location': 'Bengaluru', 'skills': 'Python, Machine Learning, Pandas, NumPy, TensorFlow',
            'experience': 0, 'education': 'M.Sc Data Science, IISc 2024',
            'bio': 'Data science enthusiast looking for ML roles.',
        },
        {
            'username': 'ananya_mobile', 'email': 'ananya@gmail.com',
            'full_name': 'Ananya Singh', 'phone': '+91-9001234567',
            'location': 'Mumbai', 'skills': 'Android, Kotlin, Java, Firebase, REST API',
            'experience': 1, 'education': 'B.Tech CSE, VIT 2023',
            'bio': 'Android developer with published apps on Play Store.',
        },
        {
            'username': 'rohan_devops', 'email': 'rohan@gmail.com',
            'full_name': 'Rohan Verma', 'phone': '+91-8800112233',
            'location': 'Delhi', 'skills': 'AWS, Docker, Kubernetes, Linux, CI/CD, Jenkins',
            'experience': 2, 'education': 'B.Tech ECE, DTU 2022',
            'bio': 'DevOps engineer with cloud infrastructure experience.',
        },
    ]

    candidates = []
    for cd in candidate_data:
        u = User(username=cd['username'], email=cd['email'], role='candidate')
        u.set_password('Candidate@123')
        db.session.add(u)
        db.session.flush()

        c = Candidate(
            user_id=u.id,
            full_name=cd['full_name'],
            phone=cd['phone'],
            location=cd['location'],
            skills=cd['skills'],
            experience_years=cd['experience'],
            education=cd['education'],
            bio=cd['bio'],
        )
        db.session.add(c)
        db.session.flush()
        candidates.append(c)

    # ----------------------------------------------------------
    # Jobs
    # ----------------------------------------------------------
    jobs_data = [
        {
            'recruiter_idx': 0,
            'title': 'Python Backend Developer',
            'location': 'Hyderabad', 'type': 'Full-time',
            'experience': '0-2 years', 'salary': '₹4L – ₹8L per annum',
            'skills': 'Python, Flask, Django, SQL, REST API, Git',
            'description': (
                'We are looking for a talented Python backend developer to join our team. '
                'You will work on building scalable REST APIs and microservices for our SaaS platform. '
                'This is a great opportunity for freshers and early-career developers.'
            ),
            'requirements': (
                '• Strong fundamentals in Python 3\n'
                '• Experience with Flask or Django\n'
                '• Basic understanding of SQL databases\n'
                '• Familiarity with Git version control\n'
                '• Good communication skills'
            ),
        },
        {
            'recruiter_idx': 0,
            'title': 'React.js Frontend Developer',
            'location': 'Remote', 'type': 'Full-time',
            'experience': '1-3 years', 'salary': '₹5L – ₹10L per annum',
            'skills': 'React, JavaScript, CSS, HTML, REST API, Git',
            'description': (
                'Join our frontend team to build beautiful, responsive web applications. '
                'You will collaborate with designers and backend developers to deliver '
                'pixel-perfect interfaces using React.js.'
            ),
            'requirements': (
                '• Proficiency in React.js and modern JavaScript (ES6+)\n'
                '• Strong HTML/CSS skills with responsive design\n'
                '• Experience consuming REST APIs\n'
                '• Knowledge of Git and code review practices'
            ),
        },
        {
            'recruiter_idx': 0,
            'title': 'Full Stack Developer (MERN)',
            'location': 'Hyderabad', 'type': 'Full-time',
            'experience': '1-2 years', 'salary': '₹6L – ₹12L per annum',
            'skills': 'React, Node.js, MongoDB, JavaScript, Express, CSS',
            'description': (
                'Exciting opportunity for a full-stack developer who can work across '
                'the entire web stack. You will be developing new features and maintaining '
                'existing ones in our React + Node.js codebase.'
            ),
            'requirements': (
                '• Good understanding of the MERN stack\n'
                '• MongoDB schema design experience\n'
                '• RESTful API design principles\n'
                '• Problem-solving mindset'
            ),
        },
        {
            'recruiter_idx': 1,
            'title': 'Data Science Intern',
            'location': 'Bengaluru', 'type': 'Internship',
            'experience': '0 years', 'salary': '₹15K – ₹25K per month',
            'skills': 'Python, Machine Learning, Pandas, NumPy, Scikit-Learn, SQL',
            'description': (
                'Infosys is hiring data science interns to work on real-world ML projects. '
                'You will analyse datasets, build predictive models, and present insights '
                'to stakeholders. Excellent learning opportunity with mentorship from senior data scientists.'
            ),
            'requirements': (
                '• Currently pursuing or recently completed a degree in CS / Data Science / Statistics\n'
                '• Basic Python programming skills\n'
                '• Familiarity with pandas and numpy\n'
                '• Understanding of basic ML concepts'
            ),
        },
        {
            'recruiter_idx': 1,
            'title': 'Java Spring Boot Developer',
            'location': 'Bengaluru', 'type': 'Full-time',
            'experience': '1-3 years', 'salary': '₹6L – ₹14L per annum',
            'skills': 'Java, Spring, Spring Boot, SQL, REST API, Maven, Git',
            'description': (
                'We need experienced Java developers to join our enterprise applications team. '
                'You will design and develop microservices using Spring Boot and work '
                'with cross-functional teams.'
            ),
            'requirements': (
                '• Strong Java 11+ development skills\n'
                '• Spring Boot and Spring MVC experience\n'
                '• Database design with MySQL or PostgreSQL\n'
                '• Microservices architecture knowledge'
            ),
        },
        {
            'recruiter_idx': 1,
            'title': 'DevOps Engineer',
            'location': 'Remote', 'type': 'Full-time',
            'experience': '1-3 years', 'salary': '₹8L – ₹18L per annum',
            'skills': 'AWS, Docker, Kubernetes, CI/CD, Linux, Jenkins, Terraform',
            'description': (
                'Looking for a DevOps engineer to manage cloud infrastructure and automate '
                'our deployment pipelines. You will work with development teams to improve '
                'software delivery velocity.'
            ),
            'requirements': (
                '• Hands-on AWS experience (EC2, S3, RDS, Lambda)\n'
                '• Docker and Kubernetes proficiency\n'
                '• CI/CD pipeline setup (Jenkins / GitHub Actions)\n'
                '• Infrastructure-as-Code with Terraform'
            ),
        },
        {
            'recruiter_idx': 0,
            'title': 'Android Developer',
            'location': 'Mumbai', 'type': 'Full-time',
            'experience': '0-2 years', 'salary': '₹4L – ₹9L per annum',
            'skills': 'Android, Kotlin, Java, Firebase, REST API, Git',
            'description': (
                'We are looking for an Android developer to build and maintain our '
                'consumer-facing mobile application. You will work with a small, agile team '
                'to ship new features every sprint.'
            ),
            'requirements': (
                '• Kotlin / Java for Android development\n'
                '• Experience with Jetpack components\n'
                '• Firebase integration (Firestore, Auth, FCM)\n'
                '• Published app on Play Store is a plus'
            ),
        },
        {
            'recruiter_idx': 1,
            'title': 'UI/UX Designer (Frontend)',
            'location': 'Hyderabad', 'type': 'Contract',
            'experience': '0-2 years', 'salary': '₹3L – ₹7L per annum',
            'skills': 'Figma, CSS, HTML, JavaScript, Bootstrap, Tailwind',
            'description': (
                'Creative UI/UX designer needed to design intuitive interfaces and '
                'convert them into clean HTML/CSS. Figma skills and a strong portfolio '
                'are key requirements for this role.'
            ),
            'requirements': (
                '• Proficiency in Figma or Adobe XD\n'
                '• HTML, CSS, and basic JavaScript\n'
                '• Eye for detail and user empathy\n'
                '• Portfolio of past design work'
            ),
        },
    ]

    jobs = []
    for jd in jobs_data:
        r = recruiters[jd['recruiter_idx']]
        j = Job(
            recruiter_id=r.id,
            title=jd['title'],
            company=r.company_name,
            location=jd['location'],
            job_type=jd['type'],
            experience_required=jd['experience'],
            salary_range=jd['salary'],
            skills_required=jd['skills'],
            description=jd['description'],
            requirements=jd['requirements'],
            deadline=datetime.utcnow() + timedelta(days=30),
        )
        db.session.add(j)
        db.session.flush()
        jobs.append(j)

    # ----------------------------------------------------------
    # Applications (a few sample applications)
    # ----------------------------------------------------------
    applications_seed = [
        # (candidate_idx, job_idx, status, score)
        (0, 0, 'shortlisted', 85.0),   # Arjun → Python Backend
        (0, 1, 'pending',     30.0),   # Arjun → React (low match)
        (1, 1, 'shortlisted', 90.0),   # Priya → React Frontend
        (1, 2, 'reviewed',    75.0),   # Priya → MERN
        (2, 3, 'shortlisted', 92.0),   # Kiran → Data Science Intern
        (2, 0, 'rejected',    40.0),   # Kiran → Python Backend
        (3, 6, 'pending',     80.0),   # Ananya → Android
        (4, 5, 'shortlisted', 88.0),   # Rohan → DevOps
        (4, 4, 'pending',     20.0),   # Rohan → Java Spring (low match)
    ]

    for cand_idx, job_idx, status, score in applications_seed:
        app = Application(
            job_id=jobs[job_idx].id,
            candidate_id=candidates[cand_idx].id,
            status=status,
            match_score=score,
            cover_letter='I am very interested in this position and believe my skills align well with your requirements.',
        )
        db.session.add(app)

    db.session.commit()
    print("✅  Sample data seeded successfully.")
    print("    Admin      → admin@smarthire.com      / Admin@123")
    print("    Recruiters → hr@techcorp.com           / Recruiter@123")
    print("               → recruit@infosys.com       / Recruiter@123")
    print("    Candidates → arjun@gmail.com (and 4 more) / Candidate@123")
