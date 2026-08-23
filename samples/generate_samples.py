"""
Script to programmatically generate realistic sample PDF resumes for testing and demonstrations.
Uses ReportLab to build multi-page and single-page PDF files with diverse qualification profiles.
"""
import os
import json
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


def create_pdf(filename: str, title: str, contact: str, sections: list):
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=2,
    )
    
    contact_style = ParagraphStyle(
        'Contact',
        parent=styles['Normal'],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#475569"),
        spaceAfter=8,
    )
    
    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#2563eb"),
        spaceBefore=8,
        spaceAfter=4,
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#334155"),
        spaceAfter=4,
    )

    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )
    
    story = []
    story.append(Paragraph(title, title_style))
    story.append(Paragraph(contact, contact_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=8))

    for sec_title, sec_content in sections:
        story.append(Paragraph(sec_title.upper(), heading_style))
        for item in sec_content:
            story.append(Paragraph(item, body_style))
        story.append(Spacer(1, 4))

    doc.build(story)
    print(f"Generated sample resume: {filename}")


def generate_all_samples(output_dir: str):
    os.makedirs(output_dir, exist_ok=True)

    # 1. Alex Chen - Senior Backend Engineer (Exceptional fit)
    create_pdf(
        os.path.join(output_dir, "candidate_1_alex_chen_senior_backend.pdf"),
        "Alex Chen",
        "Email: alex.chen@example.com | Phone: (555) 234-5678 | Location: San Francisco, CA | LinkedIn: linkedin.com/in/alexchen-dev",
        [
            ("Professional Summary", [
                "Senior Backend Software Engineer with 6+ years of experience architecting high-throughput distributed microservices, designing relational and NoSQL database systems, and deploying cloud-native containerized applications."
            ]),
            ("Technical Skills", [
                "<b>Languages & Frameworks:</b> Python, FastAPI, Django, Flask, SQL, Go, TypeScript",
                "<b>Databases & Caching:</b> PostgreSQL, MySQL, Redis, MongoDB, SQLAlchemy",
                "<b>Cloud & DevOps:</b> Docker, Kubernetes, AWS (ECS, Lambda, S3, RDS), CI/CD (GitHub Actions), Terraform, Linux",
                "<b>Architecture:</b> RESTful APIs, Microservices, Event-Driven Systems (Kafka), System Design, Unit Testing (pytest)"
            ]),
            ("Professional Experience", [
                "<b>Senior Software Engineer</b> — CloudScale Technologies (2022 – Present)",
                "• Architected core asynchronous payment processing service using FastAPI and PostgreSQL handling 15,000 requests/sec.",
                "• Designed automated Redis caching layer reducing database latency by 45%.",
                "• Containerized 12 microservices with Docker and deployed to production Kubernetes clusters via GitHub Actions CI/CD pipelines.",
                "<br/><b>Backend Engineer</b> — DataVanguard Labs (2019 – 2022)",
                "• Developed RESTful backend APIs with Python/Django and PostgreSQL for enterprise analytics dashboard.",
                "• Spearheaded migration of monolithic database to optimized PostgreSQL schema with indexing and partitioning."
            ]),
            ("Education", [
                "<b>B.S. in Computer Science</b> — University of California, Berkeley (2015 – 2019) | GPA: 3.85"
            ]),
            ("Key Projects", [
                "<b>Distributed Job Queue Engine:</b> Built high-reliability async worker framework in Python and Redis with comprehensive automated test suite."
            ])
        ]
    )

    # 2. Sarah Johnson - Full Stack Engineer (Strong fit)
    create_pdf(
        os.path.join(output_dir, "candidate_2_sarah_johnson_fullstack.pdf"),
        "Sarah Johnson",
        "Email: sarah.johnson@example.com | Phone: (555) 876-5432 | Location: Austin, TX | GitHub: github.com/sarah-j",
        [
            ("Professional Summary", [
                "Versatile Full Stack Developer with 4 years of experience building modern web applications. Skilled in React frontend development, Python backend services, relational database management, and cloud deployment."
            ]),
            ("Technical Skills", [
                "<b>Core Skills:</b> Python, React, TypeScript, JavaScript, FastAPI, Node.js, SQL, PostgreSQL, Docker, Git, REST APIs, HTML/CSS, Tailwind CSS"
            ]),
            ("Professional Experience", [
                "<b>Full Stack Software Developer</b> — NexaFlow Systems (2021 – Present)",
                "• Developed responsive user interfaces with React and TypeScript integrated with Python FastAPI backend services.",
                "• Modeled database tables and wrote optimized queries in PostgreSQL using SQLAlchemy ORM.",
                "• Deployed containerized applications using Docker and configured CI/CD deployment pipelines."
            ]),
            ("Education", [
                "<b>B.S. in Software Engineering</b> — University of Texas at Austin (2017 – 2021)"
            ]),
            ("Projects", [
                "<b>Team Collaboration Portal:</b> Full-stack web app with React, Python REST APIs, and PostgreSQL database."
            ])
        ]
    )

    # 3. David Kim - Junior Developer (Review / Moderate fit)
    create_pdf(
        os.path.join(output_dir, "candidate_3_david_kim_junior_dev.pdf"),
        "David Kim",
        "Email: david.kim@example.com | Phone: (555) 345-6789 | Location: Seattle, WA",
        [
            ("Summary", [
                "Enthusiastic Junior Software Developer with 1.5 years of experience in Python scripting, web fundamentals, and relational databases. Eager to contribute to scalable backend engineering teams."
            ]),
            ("Skills", [
                "Python, Django, SQLite, Git, HTML, CSS, JavaScript, Basic Docker, RESTful APIs"
            ]),
            ("Experience", [
                "<b>Junior Web Developer</b> — WebCraft Studio (2023 – Present)",
                "• Assisted in developing backend endpoints using Python and Django framework.",
                "• Created test fixtures and unit tests for internal API endpoints.",
                "• Maintained SQLite and PostgreSQL database migrations."
            ]),
            ("Education", [
                "<b>B.S. in Information Systems</b> — Washington State University (2019 – 2023)"
            ])
        ]
    )

    # 4. Emily Davis - Frontend Specialist (Reject for Backend role)
    create_pdf(
        os.path.join(output_dir, "candidate_4_emily_davis_frontend_specialist.pdf"),
        "Emily Davis",
        "Email: emily.davis@example.com | Phone: (555) 901-2345 | Location: New York, NY",
        [
            ("Summary", [
                "UI/UX Focused Senior Frontend Specialist with 5 years dedicated to React, Next.js, CSS animations, design systems, and Figma prototyping."
            ]),
            ("Skills", [
                "React, Next.js, JavaScript, TypeScript, CSS3, Tailwind CSS, Redux, Figma, UI/UX Design, Jest, Webpack"
            ]),
            ("Experience", [
                "<b>Lead Frontend Developer</b> — PixelCraft Media (2021 – Present)",
                "• Built pixel-perfect responsive web applications and component design systems.",
                "• Collaborated closely with design team to transform Figma wireframes into interactive React components."
            ]),
            ("Education", [
                "<b>B.A. in Graphic Design & Interactive Media</b> — Pratt Institute (2016 – 2020)"
            ])
        ]
    )

    # 5. Michael Patel - Data & ML Engineer (Strong alternate)
    create_pdf(
        os.path.join(output_dir, "candidate_5_michael_patel_data_engineer.pdf"),
        "Michael Patel",
        "Email: michael.patel@example.com | Phone: (555) 432-1098 | Location: Chicago, IL",
        [
            ("Summary", [
                "Data & Machine Learning Engineer with 4 years of experience building Python data pipelines, relational databases, ML models, and containerized backend microservices."
            ]),
            ("Skills", [
                "Python, SQL, PostgreSQL, FastAPI, Docker, PyTorch, Scikit-Learn, Pandas, NumPy, Machine Learning, AWS, Linux, Git"
            ]),
            ("Experience", [
                "<b>Machine Learning Engineer</b> — Apex Data Solutions (2021 – Present)",
                "• Built model serving REST APIs using Python FastAPI and Docker.",
                "• Optimized SQL queries and database ETL pipelines in PostgreSQL."
            ]),
            ("Education", [
                "<b>M.S. in Computer Science</b> — University of Illinois Urbana-Champaign (2019 – 2021)"
            ])
        ]
    )

    # 6. Empty PDF
    empty_doc = SimpleDocTemplate(os.path.join(output_dir, "empty_document.pdf"), pagesize=letter)
    empty_doc.build([Spacer(1, 10)])

    # 7. Invalid text file
    with open(os.path.join(output_dir, "invalid_format.txt"), "w") as f:
        f.write("This is a plain text file, not a PDF document.")

    # 8. Sample Job Descriptions JSON
    sample_jds = {
        "senior_backend_engineer": {
            "title": "Senior Python Backend Engineer",
            "department": "Core Platform Engineering",
            "text": """Position: Senior Python Backend Engineer
Department: Platform Engineering
Location: Remote / Hybrid

About the Role:
We are seeking an experienced Senior Backend Engineer to architect, build, and scale our high-throughput distributed microservices. You will work with a modern cloud stack, collaborate with cross-functional teams, and own the design of resilient backend APIs and relational database architectures.

Required Qualifications:
- 4+ years of professional software development experience in Python.
- Strong hands-on proficiency with modern Python frameworks such as FastAPI, Django, or Flask.
- Deep expertise in relational databases (PostgreSQL, MySQL) including query optimization and schema design.
- Practical experience with containerization technologies (Docker) and container orchestration.
- Proven experience designing and documenting RESTful APIs.
- Solid understanding of automated testing (pytest) and CI/CD workflows (GitHub Actions / GitLab).

Preferred Qualifications:
- Experience with in-memory caching solutions (Redis) and message brokers (Kafka/RabbitMQ).
- Familiarity with cloud platforms (AWS, GCP) and infrastructure as code.
- Knowledge of Kubernetes and microservices system design.
- Bachelor's or Master's degree in Computer Science, Software Engineering, or equivalent experience.

Key Responsibilities:
- Design, implement, and maintain scalable, secure, and resilient backend services.
- Optimize database performance, query latency, and data consistency.
- Write clean, modular, and well-tested code following best engineering practices.
- Participate in architectural reviews and mentor junior engineering peers."""
        },
        "fullstack_engineer": {
            "title": "Full Stack Software Engineer",
            "department": "Product Engineering",
            "text": """Position: Full Stack Software Engineer
Department: Product Engineering

We are looking for a versatile Full Stack Developer to build end-to-end customer-facing applications.

Required Qualifications:
- 3+ years experience with React and modern JavaScript / TypeScript.
- Strong backend experience with Python or Node.js.
- Solid experience with relational databases (SQL / PostgreSQL).
- Experience working with REST APIs and Git version control.

Preferred Qualifications:
- Experience with Docker and CI/CD pipelines.
- Familiarity with Tailwind CSS and modern UI component design."""
        }
    }

    with open(os.path.join(output_dir, "sample_job_descriptions.json"), "w") as f:
        json.dump(sample_jds, f, indent=2)

    print("All sample resumes and job descriptions generated successfully!")


if __name__ == "__main__":
    generate_all_samples("samples")
