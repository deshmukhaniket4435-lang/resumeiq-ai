"""Database seeder for skills, sample jobs, Coursera courses, and initial admin/demo users."""
import json
import os
import pandas as pd
from app.extensions import db
from app.models import Course, Job, JobRequirement, Skill, User


SKILLS_CATALOG = [
    # Programming Languages
    {
        "name": "Python",
        "category": "Programming",
        "aliases": ["python", "python3", "py"],
        "description": "General-purpose high-level language widely used in backend web development, automation, data science, and AI.",
        "learning_resources": [
            {"title": "Official Python Tutorial", "platform": "Python.org", "url": "https://docs.python.org/3/tutorial/"},
            {"title": "Python for Everybody", "platform": "freeCodeCamp / Coursera", "url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/"},
        ],
    },
    {
        "name": "Java",
        "category": "Programming",
        "aliases": ["java", "core java", "java se", "java 8", "java 17"],
        "description": "Object-oriented programming language used for enterprise applications, Android, and backend services.",
        "learning_resources": [
            {"title": "Java Programming MOOC", "platform": "University of Helsinki", "url": "https://java-programming.mooc.fi/"},
            {"title": "Oracle Java Tutorials", "platform": "Oracle Docs", "url": "https://docs.oracle.com/javase/tutorial/"},
        ],
    },
    {
        "name": "C",
        "category": "Programming",
        "aliases": ["c programming", "ansi c"],
        "description": "Foundational procedural systems programming language.",
        "learning_resources": [
            {"title": "CS50 Introduction to Computer Science", "platform": "Harvard / edX", "url": "https://cs50.harvard.edu/x/"},
        ],
    },
    {
        "name": "C++",
        "category": "Programming",
        "aliases": ["c++", "cpp", "c plus plus"],
        "description": "High-performance object-oriented and generic programming language.",
        "learning_resources": [
            {"title": "Learn C++", "platform": "learncpp.com", "url": "https://www.learncpp.com/"},
        ],
    },
    {
        "name": "JavaScript",
        "category": "Web",
        "aliases": ["javascript", "js", "es6", "ecmascript"],
        "description": "Core scripting language of the web for interactive frontends and Node.js backends.",
        "learning_resources": [
            {"title": "MDN JavaScript Guide", "platform": "MDN Web Docs", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"},
            {"title": "JavaScript Algorithms & Data Structures", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures-v8/"},
        ],
    },
    {
        "name": "TypeScript",
        "category": "Web",
        "aliases": ["typescript", "ts"],
        "description": "Strongly typed superset of JavaScript that compiles to clean JS.",
        "learning_resources": [
            {"title": "TypeScript Handbook", "platform": "TypeScriptLang", "url": "https://www.typescriptlang.org/docs/handbook/intro.html"},
        ],
    },
    {
        "name": "R",
        "category": "Data",
        "aliases": ["r programming", "rstudio"],
        "description": "Statistical computing and graphics programming language.",
        "learning_resources": [
            {"title": "R for Data Science", "platform": "Hadley Wickham", "url": "https://r4ds.hadley.nz/"},
        ],
    },
    # Web & Frameworks
    {
        "name": "HTML",
        "category": "Web",
        "aliases": ["html", "html5"],
        "description": "Standard markup language for structuring web pages.",
        "learning_resources": [
            {"title": "MDN HTML Basics", "platform": "MDN Web Docs", "url": "https://developer.mozilla.org/en-US/docs/Learn/HTML"},
        ],
    },
    {
        "name": "CSS",
        "category": "Web",
        "aliases": ["css", "css3", "scss", "sass"],
        "description": "Stylesheet language used to design and lay out web applications.",
        "learning_resources": [
            {"title": "Responsive Web Design", "platform": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn/2022/responsive-web-design/"},
        ],
    },
    {
        "name": "React",
        "category": "Web",
        "aliases": ["react", "react.js", "reactjs"],
        "description": "Component-based JavaScript library for building modern user interfaces.",
        "learning_resources": [
            {"title": "React Official Docs", "platform": "react.dev", "url": "https://react.dev/learn"},
        ],
    },
    {
        "name": "Tailwind CSS",
        "category": "Web",
        "aliases": ["tailwind", "tailwind css", "tailwindcss"],
        "description": "Utility-first CSS framework for rapid UI development.",
        "learning_resources": [
            {"title": "Tailwind CSS Docs", "platform": "Tailwind Labs", "url": "https://tailwindcss.com/docs"},
        ],
    },
    {
        "name": "Bootstrap",
        "category": "Web",
        "aliases": ["bootstrap", "bootstrap 5"],
        "description": "Popular responsive CSS component framework.",
        "learning_resources": [
            {"title": "Bootstrap Official Docs", "platform": "getbootstrap.com", "url": "https://getbootstrap.com/docs/"},
        ],
    },
    {
        "name": "Node.js",
        "category": "Backend",
        "aliases": ["node", "node.js", "nodejs"],
        "description": "Server-side JavaScript runtime environment.",
        "learning_resources": [
            {"title": "Node.js Learn", "platform": "nodejs.org", "url": "https://nodejs.org/en/learn"},
        ],
    },
    {
        "name": "Express.js",
        "category": "Backend",
        "aliases": ["express", "express.js", "expressjs"],
        "description": "Minimalist web framework for Node.js.",
        "learning_resources": [
            {"title": "Express Guide", "platform": "expressjs.com", "url": "https://expressjs.com/en/guide/routing.html"},
        ],
    },
    {
        "name": "Flask",
        "category": "Backend",
        "aliases": ["flask", "flask api"],
        "description": "Lightweight Python WSGI web framework for REST APIs and web apps.",
        "learning_resources": [
            {"title": "Flask Mega-Tutorial & Official Docs", "platform": "Pallets Projects", "url": "https://flask.palletsprojects.com/"},
        ],
    },
    {
        "name": "Django",
        "category": "Backend",
        "aliases": ["django", "django rest framework", "drf"],
        "description": "Batteries-included Python web framework.",
        "learning_resources": [
            {"title": "Django Official Tutorial", "platform": "djangoproject.com", "url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/"},
        ],
    },
    {
        "name": "FastAPI",
        "category": "Backend",
        "aliases": ["fastapi"],
        "description": "Modern high-performance Python API framework.",
        "learning_resources": [
            {"title": "FastAPI User Guide", "platform": "tiangolo", "url": "https://fastapi.tiangolo.com/tutorial/"},
        ],
    },
    {
        "name": "Spring Boot",
        "category": "Backend",
        "aliases": ["spring boot", "spring", "springboot"],
        "description": "Java framework for production-grade microservices and REST APIs.",
        "learning_resources": [
            {"title": "Spring Boot Guides", "platform": "spring.io", "url": "https://spring.io/guides"},
        ],
    },
    {
        "name": "REST API",
        "category": "Backend",
        "aliases": ["rest api", "restful", "rest apis", "api development", "apis"],
        "description": "Architectural style for designing scalable HTTP web services.",
        "learning_resources": [
            {"title": "RESTful API Design Best Practices", "platform": "restfulapi.net", "url": "https://restfulapi.net/"},
        ],
    },
    # Databases
    {
        "name": "SQL",
        "category": "Database",
        "aliases": ["sql", "t-sql", "pl/sql", "queries", "joins"],
        "description": "Structured Query Language for querying and managing relational databases.",
        "learning_resources": [
            {"title": "SQLBolt Interactive Lessons", "platform": "SQLBolt", "url": "https://sqlbolt.com/"},
            {"title": "Mode SQL Tutorial", "platform": "Mode Analytics", "url": "https://mode.com/sql-tutorial/"},
        ],
    },
    {
        "name": "MySQL",
        "category": "Database",
        "aliases": ["mysql"],
        "description": "Widely deployed open-source relational database management system.",
        "learning_resources": [
            {"title": "MySQL Tutorial", "platform": "MySQL Docs", "url": "https://dev.mysql.com/doc/refman/8.0/en/tutorial.html"},
        ],
    },
    {
        "name": "PostgreSQL",
        "category": "Database",
        "aliases": ["postgresql", "postgres"],
        "description": "Advanced open-source object-relational database system.",
        "learning_resources": [
            {"title": "PostgreSQL Tutorial", "platform": "postgresqltutorial.com", "url": "https://www.postgresqltutorial.com/"},
        ],
    },
    {
        "name": "MongoDB",
        "category": "Database",
        "aliases": ["mongodb", "mongo", "nosql"],
        "description": "Document-oriented NoSQL database for flexible JSON-like schemas.",
        "learning_resources": [
            {"title": "MongoDB University Free Courses", "platform": "MongoDB", "url": "https://learn.mongodb.com/"},
        ],
    },
    {
        "name": "SQLite",
        "category": "Database",
        "aliases": ["sqlite", "sqlite3"],
        "description": "Lightweight embedded relational SQL database engine.",
        "learning_resources": [
            {"title": "SQLite Tutorial", "platform": "sqlitetutorial.net", "url": "https://www.sqlitetutorial.net/"},
        ],
    },
    {
        "name": "Data Modeling",
        "category": "Database",
        "aliases": ["data modeling", "database design", "erd", "normalization", "schema design"],
        "description": "Designing normalized schemas, entity relationships, and indexing strategies.",
        "learning_resources": [
            {"title": "Database Design & Modeling", "platform": "Kaggle / Coursera", "url": "https://www.kaggle.com/learn/intro-to-sql"},
        ],
    },
    # Data Analytics, BI & AI/ML
    {
        "name": "Excel",
        "category": "Data",
        "aliases": ["excel", "ms excel", "microsoft excel", "pivot tables", "vlookup"],
        "description": "Spreadsheet software for data cleaning, pivot tables, formulas, and business reporting.",
        "learning_resources": [
            {"title": "Excel Skills for Business", "platform": "Microsoft Learn", "url": "https://support.microsoft.com/en-us/excel"},
        ],
    },
    {
        "name": "Power BI",
        "category": "Data",
        "aliases": ["power bi", "powerbi", "microsoft power bi"],
        "description": "Microsoft business intelligence tool for interactive dashboards and DAX modeling.",
        "learning_resources": [
            {"title": "Get Started with Microsoft Power BI", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi"},
        ],
    },
    {
        "name": "DAX",
        "category": "Data",
        "aliases": ["dax", "data analysis expressions"],
        "description": "Formula and query language used in Power BI, Analysis Services, and Power Pivot.",
        "learning_resources": [
            {"title": "Use DAX in Power BI Desktop", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/dax-power-bi/"},
        ],
    },
    {
        "name": "Power Query",
        "category": "Data",
        "aliases": ["power query", "m language", "power pivot"],
        "description": "Data transformation and preparation engine inside Excel and Power BI.",
        "learning_resources": [
            {"title": "Transform Data in Power BI", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/power-query/"},
        ],
    },
    {
        "name": "Tableau",
        "category": "Data",
        "aliases": ["tableau", "tableau desktop"],
        "description": "Visual analytics platform for building executive dashboards and stories.",
        "learning_resources": [
            {"title": "Tableau Free Training Videos", "platform": "Tableau", "url": "https://www.tableau.com/learn/training"},
        ],
    },
    {
        "name": "Pandas",
        "category": "Data",
        "aliases": ["pandas"],
        "description": "Python library for high-performance data manipulation and DataFrame analysis.",
        "learning_resources": [
            {"title": "Kaggle Pandas Micro-Course", "platform": "Kaggle", "url": "https://www.kaggle.com/learn/pandas"},
        ],
    },
    {
        "name": "NumPy",
        "category": "Data",
        "aliases": ["numpy"],
        "description": "Fundamental Python package for numerical arrays and vectorized computation.",
        "learning_resources": [
            {"title": "NumPy Quickstart", "platform": "numpy.org", "url": "https://numpy.org/doc/stable/user/quickstart.html"},
        ],
    },
    {
        "name": "Machine Learning",
        "category": "AI/ML",
        "aliases": ["machine learning", "ml", "supervised learning", "unsupervised learning"],
        "description": "Building predictive models using regression, classification, clustering, and evaluation metrics.",
        "learning_resources": [
            {"title": "Machine Learning Specialization", "platform": "DeepLearning.AI / Coursera", "url": "https://www.coursera.org/specializations/machine-learning-introduction"},
            {"title": "Intro to Machine Learning", "platform": "Kaggle", "url": "https://www.kaggle.com/learn/intro-to-machine-learning"},
        ],
    },
    {
        "name": "Scikit-learn",
        "category": "AI/ML",
        "aliases": ["scikit-learn", "sklearn", "scikit learn"],
        "description": "Python machine learning library for preprocessing, modeling, and model selection.",
        "learning_resources": [
            {"title": "Scikit-learn User Guide", "platform": "scikit-learn.org", "url": "https://scikit-learn.org/stable/user_guide.html"},
        ],
    },
    {
        "name": "TensorFlow",
        "category": "AI/ML",
        "aliases": ["tensorflow", "tf", "keras"],
        "description": "End-to-end open-source deep learning platform.",
        "learning_resources": [
            {"title": "TensorFlow Tutorials", "platform": "tensorflow.org", "url": "https://www.tensorflow.org/tutorials"},
        ],
    },
    {
        "name": "PyTorch",
        "category": "AI/ML",
        "aliases": ["pytorch", "torch"],
        "description": "Flexible deep learning framework favored in research and production AI.",
        "learning_resources": [
            {"title": "Learn the Basics — PyTorch", "platform": "pytorch.org", "url": "https://pytorch.org/tutorials/beginner/basics/intro.html"},
        ],
    },
    {
        "name": "NLP",
        "category": "AI/ML",
        "aliases": ["nlp", "natural language processing", "nltk", "spacy", "tf-idf", "text mining"],
        "description": "Processing and extracting meaning from human text data.",
        "learning_resources": [
            {"title": "Hugging Face NLP Course", "platform": "Hugging Face", "url": "https://huggingface.co/learn/nlp-course"},
        ],
    },
    {
        "name": "Deep Learning",
        "category": "AI/ML",
        "aliases": ["deep learning", "neural networks", "cnn", "rnn", "transformers"],
        "description": "Multi-layer neural architectures for vision, speech, and language tasks.",
        "learning_resources": [
            {"title": "Fast.ai Practical Deep Learning", "platform": "fast.ai", "url": "https://course.fast.ai/"},
        ],
    },
    {
        "name": "Statistics",
        "category": "Data",
        "aliases": ["statistics", "statistical analysis", "probability", "hypothesis testing", "a/b testing"],
        "description": "Probability distributions, hypothesis testing, regression, and experimental design.",
        "learning_resources": [
            {"title": "Statistics and Probability", "platform": "Khan Academy", "url": "https://www.khanacademy.org/math/statistics-probability"},
        ],
    },
    {
        "name": "Data Visualization",
        "category": "Data",
        "aliases": ["data visualization", "matplotlib", "seaborn", "plotly", "charts", "dashboards"],
        "description": "Communicating analytical findings through clear charts and interactive dashboards.",
        "learning_resources": [
            {"title": "Data Visualization Course", "platform": "Kaggle", "url": "https://www.kaggle.com/learn/data-visualization"},
        ],
    },
    {
        "name": "ETL",
        "category": "Data",
        "aliases": ["etl", "data pipelines", "data cleaning", "data wrangling"],
        "description": "Extracting, transforming, and loading datasets reliably into analytics stores.",
        "learning_resources": [
            {"title": "Data Cleaning Micro-Course", "platform": "Kaggle", "url": "https://www.kaggle.com/learn/data-cleaning"},
        ],
    },
    {
        "name": "Business Intelligence",
        "category": "Business",
        "aliases": ["business intelligence", "bi", "kpi", "reporting", "requirements gathering"],
        "description": "Translating raw operational metrics into actionable business decisions.",
        "learning_resources": [
            {"title": "Google Data Analytics Certificate Overview", "platform": "Coursera", "url": "https://www.coursera.org/professional-certificates/google-data-analytics"},
        ],
    },
    # Engineering & Cloud Tools
    {
        "name": "Git",
        "category": "Tools",
        "aliases": ["git", "github", "gitlab", "version control"],
        "description": "Distributed version control system for collaborative software engineering.",
        "learning_resources": [
            {"title": "Pro Git Book", "platform": "git-scm.com", "url": "https://git-scm.com/book/en/v2"},
        ],
    },
    {
        "name": "Docker",
        "category": "Cloud",
        "aliases": ["docker", "containers", "containerization"],
        "description": "Platform for packaging applications into reproducible containers.",
        "learning_resources": [
            {"title": "Docker Getting Started", "platform": "docs.docker.com", "url": "https://docs.docker.com/get-started/"},
        ],
    },
    {
        "name": "AWS",
        "category": "Cloud",
        "aliases": ["aws", "amazon web services", "ec2", "s3"],
        "description": "Cloud computing platform for hosting, storage, and managed ML services.",
        "learning_resources": [
            {"title": "AWS Skill Builder Free Tier", "platform": "AWS Training", "url": "https://explore.skillbuilder.aws/"},
        ],
    },
    {
        "name": "Linux",
        "category": "Tools",
        "aliases": ["linux", "ubuntu", "bash", "shell scripting"],
        "description": "Operating system fundamentals, CLI workflows, and shell scripting.",
        "learning_resources": [
            {"title": "Linux Journey", "platform": "linuxjourney.com", "url": "https://linuxjourney.com/"},
        ],
    },
    {
        "name": "Unit Testing",
        "category": "Engineering",
        "aliases": ["unit testing", "pytest", "jest", "testing", "qa"],
        "description": "Automated verification of software components for reliability.",
        "learning_resources": [
            {"title": "Pytest Documentation", "platform": "pytest.org", "url": "https://docs.pytest.org/"},
        ],
    },
    {
        "name": "Data Structures & Algorithms",
        "category": "Engineering",
        "aliases": ["data structures", "algorithms", "dsa", "oop", "object oriented programming"],
        "description": "Core computer science foundations for efficient problem solving.",
        "learning_resources": [
            {"title": "NeetCode Roadmap", "platform": "neetcode.io", "url": "https://neetcode.io/roadmap"},
        ],
    },
    # Soft Skills
    {
        "name": "Communication",
        "category": "Soft Skill",
        "aliases": ["communication", "verbal communication", "written communication", "presentation"],
        "description": "Clearly conveying technical and business ideas to stakeholders and teammates.",
        "learning_resources": [
            {"title": "Improving Communication Skills", "platform": "Wharton / Coursera", "url": "https://www.coursera.org/learn/wharton-communication-skills"},
        ],
    },
    {
        "name": "Teamwork",
        "category": "Soft Skill",
        "aliases": ["teamwork", "collaboration", "team player", "cross-functional"],
        "description": "Collaborating effectively across engineering, design, and product teams.",
        "learning_resources": [
            {"title": "Atlassian Team Playbook", "platform": "Atlassian", "url": "https://www.atlassian.com/team-playbook"},
        ],
    },
    {
        "name": "Problem Solving",
        "category": "Soft Skill",
        "aliases": ["problem solving", "analytical thinking", "critical thinking", "troubleshooting"],
        "description": "Breaking complex ambiguous problems into testable solutions.",
        "learning_resources": [
            {"title": "Structured Problem Solving", "platform": "Coursera", "url": "https://www.coursera.org/learn/problem-solving"},
        ],
    },
    {
        "name": "Leadership",
        "category": "Soft Skill",
        "aliases": ["leadership", "mentoring", "project management", "ownership"],
        "description": "Guiding initiatives, unblocking teammates, and taking ownership of outcomes.",
        "learning_resources": [
            {"title": "Google Project Management Foundations", "platform": "Coursera", "url": "https://www.coursera.org/learn/project-management-foundations"},
        ],
    },
    {
        "name": "Agile",
        "category": "Soft Skill",
        "aliases": ["agile", "scrum", "kanban", "jira"],
        "description": "Iterative software delivery and sprint collaboration methodology.",
        "learning_resources": [
            {"title": "Scrum Guide", "platform": "scrumguides.org", "url": "https://scrumguides.org/"},
        ],
    },
]


SAMPLE_JOBS = [
    # 1. Data Analyst (4)
    {
        "title": "Junior Data Analyst",
        "company_name": "InsightPulse Analytics (Sample)",
        "category": "Data Analyst",
        "location": "Bengaluru / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.5 - 7.0 LPA (Sample)",
        "description": "Analyze customer behavior and sales datasets using SQL, Python, and Excel. Build automated Power BI dashboards, clean messy datasets, apply statistics for A/B insights, and present findings clearly to business stakeholders.",
        "skills": ["Python", "SQL", "Excel", "Power BI", "Statistics", "Data Visualization", "Communication"],
    },
    {
        "title": "Marketing & Product Data Analyst",
        "company_name": "MetricFlow Digital (Sample)",
        "category": "Data Analyst",
        "location": "Remote",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 5.0 - 8.0 LPA (Sample)",
        "description": "Track funnel conversion metrics, write SQL queries on MySQL warehouses, perform exploratory analysis in Pandas and Excel, and build interactive Tableau executive dashboards.",
        "skills": ["SQL", "MySQL", "Excel", "Tableau", "Pandas", "Data Visualization", "Statistics"],
    },
    {
        "title": "Operations Data Analyst",
        "company_name": "FinEdge Services (Sample)",
        "category": "Data Analyst",
        "location": "Mumbai / On-site",
        "experience_level": "Junior (1-3 yrs)",
        "salary_range": "INR 5.5 - 8.5 LPA (Sample)",
        "description": "Monitor daily KPIs, automate Excel reporting using Python and Pandas, execute ETL checks against SQL databases, and deliver Power BI operational reports.",
        "skills": ["Excel", "SQL", "Python", "Pandas", "Power BI", "ETL", "Problem Solving"],
    },
    {
        "title": "Associate Healthcare Data Analyst",
        "company_name": "MediCore HealthTech (Sample)",
        "category": "Data Analyst",
        "location": "Pune / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.8 - 7.5 LPA (Sample)",
        "description": "Clean clinical operational datasets, run statistical hypothesis tests, create Tableau visualizations, and collaborate with cross-functional teams.",
        "skills": ["SQL", "Statistics", "Python", "Excel", "Tableau", "Data Visualization", "Teamwork"],
    },
    # 2. Python Developer (4)
    {
        "title": "Junior Python Backend Developer",
        "company_name": "CloudCraft Systems (Sample)",
        "category": "Python Developer",
        "location": "Bengaluru / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 5.0 - 8.0 LPA (Sample)",
        "description": "Build scalable REST APIs using Python and Flask, integrate SQLite/PostgreSQL databases, write unit tests with Pytest, and manage code with Git.",
        "skills": ["Python", "Flask", "REST API", "SQL", "PostgreSQL", "Git", "Unit Testing"],
    },
    {
        "title": "Python Automation & API Engineer",
        "company_name": "AutoScale Labs (Sample)",
        "category": "Python Developer",
        "location": "Remote",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.5 - 7.5 LPA (Sample)",
        "description": "Develop Python scripts and FastAPI microservices to automate data workflows, parse documents, interact with MySQL and MongoDB, and deploy on Linux.",
        "skills": ["Python", "FastAPI", "REST API", "MySQL", "MongoDB", "Linux", "Git"],
    },
    {
        "title": "Python Django Developer",
        "company_name": "NexaCommerce Tech (Sample)",
        "category": "Python Developer",
        "location": "Hyderabad / Hybrid",
        "experience_level": "Junior (1-3 yrs)",
        "salary_range": "INR 6.0 - 9.5 LPA (Sample)",
        "description": "Architect backend web services with Python and Django, design PostgreSQL schemas, implement authentication, and containerize services using Docker.",
        "skills": ["Python", "Django", "PostgreSQL", "REST API", "Docker", "Git", "Unit Testing"],
    },
    {
        "title": "Python Data & Scripting Developer",
        "company_name": "StreamLine Analytics (Sample)",
        "category": "Python Developer",
        "location": "Chennai / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.5 - 7.0 LPA (Sample)",
        "description": "Write modular Python pipelines using Pandas and NumPy, query SQL databases, expose Flask endpoints, and collaborate in Agile sprints.",
        "skills": ["Python", "Pandas", "NumPy", "Flask", "SQL", "Git", "Agile"],
    },
    # 3. Web Developer (4)
    {
        "title": "Frontend Web Developer (React)",
        "company_name": "PixelForge Studio (Sample)",
        "category": "Web Developer",
        "location": "Remote",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.5 - 7.5 LPA (Sample)",
        "description": "Build responsive SaaS user interfaces with React, JavaScript, HTML5, CSS3, and Tailwind CSS. Integrate REST APIs and collaborate closely with UI/UX designers.",
        "skills": ["HTML", "CSS", "JavaScript", "React", "Tailwind CSS", "REST API", "Git"],
    },
    {
        "title": "Junior UI Web Developer",
        "company_name": "BrightWave Media (Sample)",
        "category": "Web Developer",
        "location": "Mumbai / Hybrid",
        "experience_level": "Fresher / 0-1 yr",
        "salary_range": "INR 3.6 - 5.5 LPA (Sample)",
        "description": "Create accessible, mobile-first landing pages and interactive dashboards using HTML, CSS, JavaScript, Bootstrap, and Git version control.",
        "skills": ["HTML", "CSS", "JavaScript", "Bootstrap", "Git", "Communication", "Teamwork"],
    },
    {
        "title": "React & TypeScript Web Developer",
        "company_name": "AeroSoft Digital (Sample)",
        "category": "Web Developer",
        "location": "Bengaluru / Hybrid",
        "experience_level": "Junior (1-2 yrs)",
        "salary_range": "INR 5.5 - 9.0 LPA (Sample)",
        "description": "Develop modern single-page web applications using React, TypeScript, Tailwind CSS, and REST APIs with strong attention to performance and testing.",
        "skills": ["React", "TypeScript", "JavaScript", "HTML", "CSS", "Tailwind CSS", "Git"],
    },
    {
        "title": "Web Application Developer",
        "company_name": "EduSpark Platforms (Sample)",
        "category": "Web Developer",
        "location": "Pune / Remote",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.2 - 6.8 LPA (Sample)",
        "description": "Implement interactive student portals in React and JavaScript, style components with CSS and Tailwind, and connect to backend JSON APIs.",
        "skills": ["HTML", "CSS", "JavaScript", "React", "REST API", "Problem Solving", "Teamwork"],
    },
    # 4. Full Stack Developer (4)
    {
        "title": "MERN Full Stack Developer",
        "company_name": "LaunchPad Labs (Sample)",
        "category": "Full Stack Developer",
        "location": "Bengaluru / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 5.5 - 9.0 LPA (Sample)",
        "description": "Design and build end-to-end web products using MongoDB, Express.js, React, and Node.js. Implement secure JWT authentication and responsive Tailwind UIs.",
        "skills": ["React", "Node.js", "Express.js", "MongoDB", "JavaScript", "HTML", "CSS", "Git"],
    },
    {
        "title": "Python & React Full Stack Developer",
        "company_name": "VeloceTech Solutions (Sample)",
        "category": "Full Stack Developer",
        "location": "Remote",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 5.5 - 8.5 LPA (Sample)",
        "description": "Build AI-ready web applications with a React + Tailwind frontend and Python Flask REST APIs backed by SQL/PostgreSQL databases.",
        "skills": ["Python", "Flask", "React", "JavaScript", "SQL", "HTML", "CSS", "REST API", "Git"],
    },
    {
        "title": "Full Stack Web Engineer (SQL & Node)",
        "company_name": "FinTrack Cloud (Sample)",
        "category": "Full Stack Developer",
        "location": "Hyderabad / Hybrid",
        "experience_level": "Junior (1-3 yrs)",
        "salary_range": "INR 6.5 - 10.0 LPA (Sample)",
        "description": "Own frontend React features and Node.js backend APIs connected to MySQL/PostgreSQL. Write automated tests and deploy with Docker.",
        "skills": ["React", "Node.js", "JavaScript", "TypeScript", "SQL", "MySQL", "Docker", "REST API"],
    },
    {
        "title": "Junior Full Stack Java & React Developer",
        "company_name": "CoreBridge Enterprise (Sample)",
        "category": "Full Stack Developer",
        "location": "Pune / On-site",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 5.0 - 8.0 LPA (Sample)",
        "description": "Build enterprise web modules using Java Spring Boot REST APIs, React frontend components, MySQL databases, and Agile workflows.",
        "skills": ["Java", "Spring Boot", "React", "JavaScript", "MySQL", "HTML", "CSS", "Git"],
    },
    # 5. Software Developer (4)
    {
        "title": "Associate Software Development Engineer",
        "company_name": "QuantumGrid Software (Sample)",
        "category": "Software Developer",
        "location": "Bengaluru / On-site",
        "experience_level": "Fresher / 0-2 yrs",
        "salary_range": "INR 6.0 - 9.5 LPA (Sample)",
        "description": "Solve algorithmic problems and build reliable backend modules using Java or Python, C++, SQL, Data Structures & Algorithms, and Git.",
        "skills": ["Java", "Python", "C++", "SQL", "Data Structures & Algorithms", "Git", "Problem Solving"],
    },
    {
        "title": "Junior Software Engineer (C++ / Systems)",
        "company_name": "EmbedSys Innovations (Sample)",
        "category": "Software Developer",
        "location": "Chennai / On-site",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 5.0 - 8.0 LPA (Sample)",
        "description": "Develop high-efficiency desktop and systems software in C and C++ on Linux, optimize memory usage, and maintain unit test suites.",
        "skills": ["C", "C++", "Linux", "Data Structures & Algorithms", "Git", "Unit Testing", "Problem Solving"],
    },
    {
        "title": "Software Developer (Java & SQL)",
        "company_name": "BluePeak Systems (Sample)",
        "category": "Software Developer",
        "location": "Noida / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.8 - 7.5 LPA (Sample)",
        "description": "Develop object-oriented Java applications, write optimized MySQL queries, build REST APIs, and collaborate in Agile Scrum teams.",
        "skills": ["Java", "Spring Boot", "SQL", "MySQL", "REST API", "Git", "Agile"],
    },
    {
        "title": "Cloud Software Developer",
        "company_name": "StratosApps Inc. (Sample)",
        "category": "Software Developer",
        "location": "Remote",
        "experience_level": "Junior (1-2 yrs)",
        "salary_range": "INR 6.0 - 9.0 LPA (Sample)",
        "description": "Build and deploy Python and JavaScript cloud microservices using Docker, AWS, PostgreSQL, and automated unit testing.",
        "skills": ["Python", "JavaScript", "Docker", "AWS", "PostgreSQL", "REST API", "Git"],
    },
    # 6. Data Scientist (4)
    {
        "title": "Junior Data Scientist",
        "company_name": "DeepSight AI Labs (Sample)",
        "category": "Data Scientist",
        "location": "Bengaluru / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 6.5 - 10.5 LPA (Sample)",
        "description": "Build predictive models in Python using Pandas, NumPy, Scikit-learn, and Statistics. Extract insights from SQL databases and communicate results with visualizations.",
        "skills": ["Python", "Pandas", "NumPy", "Scikit-learn", "Machine Learning", "Statistics", "SQL", "Data Visualization"],
    },
    {
        "title": "Applied Data Scientist (NLP & Analytics)",
        "company_name": "LexiQuant Analytics (Sample)",
        "category": "Data Scientist",
        "location": "Remote",
        "experience_level": "Junior (1-3 yrs)",
        "salary_range": "INR 7.0 - 11.5 LPA (Sample)",
        "description": "Apply NLP, TF-IDF, text classification, and statistical modeling using Python, Scikit-learn, Pandas, and Jupyter workflows.",
        "skills": ["Python", "NLP", "Machine Learning", "Scikit-learn", "Pandas", "Statistics", "Communication"],
    },
    {
        "title": "Data Science Associate (Forecasting)",
        "company_name": "RetailPulse IQ (Sample)",
        "category": "Data Scientist",
        "location": "Mumbai / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 6.0 - 9.5 LPA (Sample)",
        "description": "Develop demand forecasting and customer churn models using Python, R or Scikit-learn, SQL, Statistics, and Tableau dashboards.",
        "skills": ["Python", "Statistics", "Machine Learning", "SQL", "Pandas", "NumPy", "Tableau"],
    },
    {
        "title": "Associate Quantitative Data Scientist",
        "company_name": "FinMetrics Research (Sample)",
        "category": "Data Scientist",
        "location": "Gurugram / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 7.0 - 11.0 LPA (Sample)",
        "description": "Perform statistical modeling, feature engineering, A/B experimentation, and supervised ML modeling using Python, NumPy, Pandas, and SQL.",
        "skills": ["Python", "Statistics", "Pandas", "NumPy", "Machine Learning", "SQL", "Problem Solving"],
    },
    # 7. Machine Learning Engineer (4)
    {
        "title": "Junior Machine Learning Engineer",
        "company_name": "NeuralForge AI (Sample)",
        "category": "Machine Learning Engineer",
        "location": "Bengaluru / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 7.0 - 12.0 LPA (Sample)",
        "description": "Train, evaluate, and deploy ML models using Python, Scikit-learn, PyTorch or TensorFlow, and expose inference via Flask/FastAPI and Docker.",
        "skills": ["Python", "Machine Learning", "Scikit-learn", "PyTorch", "Flask", "Docker", "Git"],
    },
    {
        "title": "NLP Machine Learning Engineer",
        "company_name": "TextMind Robotics (Sample)",
        "category": "Machine Learning Engineer",
        "location": "Remote",
        "experience_level": "Junior (1-3 yrs)",
        "salary_range": "INR 8.0 - 13.0 LPA (Sample)",
        "description": "Build document parsing, semantic similarity, and transformer NLP pipelines with Python, NLP, Scikit-learn, PyTorch, and FastAPI.",
        "skills": ["Python", "NLP", "Machine Learning", "Deep Learning", "PyTorch", "FastAPI", "REST API"],
    },
    {
        "title": "Computer Vision & Deep Learning Engineer",
        "company_name": "VisionCore Tech (Sample)",
        "category": "Machine Learning Engineer",
        "location": "Hyderabad / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 6.5 - 11.0 LPA (Sample)",
        "description": "Develop neural network pipelines in TensorFlow and PyTorch, optimize inference on Linux/Docker, and collaborate with software engineers.",
        "skills": ["Python", "Deep Learning", "TensorFlow", "PyTorch", "NumPy", "Docker", "Linux"],
    },
    {
        "title": "MLOps & Model Deployment Engineer",
        "company_name": "ScaleAI Platforms (Sample)",
        "category": "Machine Learning Engineer",
        "location": "Pune / Hybrid",
        "experience_level": "Junior (1-2 yrs)",
        "salary_range": "INR 7.5 - 12.0 LPA (Sample)",
        "description": "Productionize Scikit-learn and deep learning models using Python, Flask, Docker, AWS, SQL, and automated testing.",
        "skills": ["Python", "Machine Learning", "Scikit-learn", "Docker", "AWS", "Flask", "Unit Testing"],
    },
    # 8. Business Analyst (4)
    {
        "title": "Junior Business Analyst",
        "company_name": "StratEdge Consulting (Sample)",
        "category": "Business Analyst",
        "location": "Mumbai / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.5 - 7.5 LPA (Sample)",
        "description": "Gather business requirements, write user stories, analyze KPIs with Excel and SQL, build Power BI reports, and communicate insights to leadership.",
        "skills": ["Excel", "SQL", "Power BI", "Business Intelligence", "Communication", "Teamwork", "Problem Solving"],
    },
    {
        "title": "IT Business Systems Analyst",
        "company_name": "EnterpriseFlow Corp (Sample)",
        "category": "Business Analyst",
        "location": "Bengaluru / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 5.0 - 8.0 LPA (Sample)",
        "description": "Bridge product stakeholders and engineering teams in Agile sprints. Document workflows, query MySQL data, and deliver Tableau dashboards.",
        "skills": ["SQL", "MySQL", "Excel", "Tableau", "Agile", "Communication", "Business Intelligence"],
    },
    {
        "title": "Product & Growth Business Analyst",
        "company_name": "CartPulse Commerce (Sample)",
        "category": "Business Analyst",
        "location": "Remote",
        "experience_level": "Junior (1-2 yrs)",
        "salary_range": "INR 5.5 - 8.5 LPA (Sample)",
        "description": "Evaluate product experiments using Statistics, SQL, Excel, and Data Visualization tools to guide roadmap prioritization.",
        "skills": ["SQL", "Excel", "Statistics", "Data Visualization", "Power BI", "Communication", "Leadership"],
    },
    {
        "title": "Financial & Operations Business Analyst",
        "company_name": "SummitCapital Tech (Sample)",
        "category": "Business Analyst",
        "location": "Gurugram / On-site",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 5.0 - 7.8 LPA (Sample)",
        "description": "Build executive KPI packs in Excel and Power BI, validate operational data with Python or SQL, and partner with finance teams.",
        "skills": ["Excel", "Power BI", "SQL", "Python", "Business Intelligence", "Communication", "Teamwork"],
    },
    # 9. SQL Developer (4)
    {
        "title": "Junior SQL Database Developer",
        "company_name": "DataVault Systems (Sample)",
        "category": "SQL Developer",
        "location": "Chennai / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.5 - 7.2 LPA (Sample)",
        "description": "Write complex SQL queries, stored procedures, views, and triggers in MySQL and PostgreSQL. Optimize slow queries and maintain normalized schemas.",
        "skills": ["SQL", "MySQL", "PostgreSQL", "Data Modeling", "ETL", "Problem Solving"],
    },
    {
        "title": "SQL & ETL Data Developer",
        "company_name": "PipeLine DataWorks (Sample)",
        "category": "SQL Developer",
        "location": "Hyderabad / Hybrid",
        "experience_level": "Junior (1-3 yrs)",
        "salary_range": "INR 5.5 - 8.5 LPA (Sample)",
        "description": "Build reliable ETL workflows using SQL, Python, and Pandas to feed Power BI reporting marts and ensure data integrity.",
        "skills": ["SQL", "ETL", "Python", "Pandas", "Power BI", "Data Modeling", "MySQL"],
    },
    {
        "title": "Database & Reporting SQL Developer",
        "company_name": "OmniRetail Solutions (Sample)",
        "category": "SQL Developer",
        "location": "Pune / On-site",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.2 - 6.8 LPA (Sample)",
        "description": "Develop SQL reporting datasets, validate Excel extracts, optimize relational tables, and support Tableau dashboards.",
        "skills": ["SQL", "MySQL", "Excel", "Tableau", "Data Modeling", "Communication"],
    },
    {
        "title": "Backend SQL & Python Developer",
        "company_name": "LedgerSync Fintech (Sample)",
        "category": "SQL Developer",
        "location": "Remote",
        "experience_level": "Junior (1-2 yrs)",
        "salary_range": "INR 5.8 - 9.0 LPA (Sample)",
        "description": "Design transactional PostgreSQL and SQLite schemas, build Python data access APIs, and ensure high query performance.",
        "skills": ["SQL", "PostgreSQL", "SQLite", "Python", "Data Modeling", "Git", "Unit Testing"],
    },
    # 10. Power BI Developer (4)
    {
        "title": "Junior Power BI Developer",
        "company_name": "InsightGrid BI (Sample)",
        "category": "Power BI Developer",
        "location": "Bengaluru / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 4.5 - 7.5 LPA (Sample)",
        "description": "Design interactive Power BI dashboards, write DAX measures, transform datasets with Power Query, and connect SQL Server/MySQL warehouses for KPI reporting.",
        "skills": ["Power BI", "DAX", "Power Query", "SQL", "Excel", "Data Modeling", "Data Visualization"],
    },
    {
        "title": "Power BI & Business Intelligence Analyst",
        "company_name": "MetricPulse Enterprise (Sample)",
        "category": "Power BI Developer",
        "location": "Mumbai / Hybrid",
        "experience_level": "Entry Level (0-2 yrs)",
        "salary_range": "INR 5.0 - 8.0 LPA (Sample)",
        "description": "Build executive Power BI reports, optimize star-schema data models, automate ETL data refreshes, and collaborate with finance and sales stakeholders.",
        "skills": ["Power BI", "SQL", "Excel", "Business Intelligence", "ETL", "Data Modeling", "Communication"],
    },
    {
        "title": "Power BI Reporting & Data Visualization Specialist",
        "company_name": "ClarityWorks Analytics (Sample)",
        "category": "Power BI Developer",
        "location": "Remote",
        "experience_level": "Junior (1-2 yrs)",
        "salary_range": "INR 5.5 - 8.5 LPA (Sample)",
        "description": "Create drill-through Power BI dashboards, implement row-level security, write complex DAX time-intelligence calculations, and validate data accuracy with Python/SQL.",
        "skills": ["Power BI", "DAX", "SQL", "Python", "Data Visualization", "Business Intelligence", "Problem Solving"],
    },
    {
        "title": "Associate BI Developer (Power BI & SQL)",
        "company_name": "ApexFlow Systems (Sample)",
        "category": "Power BI Developer",
        "location": "Pune / Hybrid",
        "experience_level": "Fresher / 0-2 yrs",
        "salary_range": "INR 4.2 - 6.8 LPA (Sample)",
        "description": "Connect relational databases to Power BI Desktop, clean datasets using Power Query, build KPI scorecards, and document reporting requirements.",
        "skills": ["Power BI", "Power Query", "SQL", "MySQL", "Excel", "Data Visualization", "Teamwork"],
    },
]


def _seed_courses_from_datasets(datasets_dir: str):
    """Idempotently load Coursera courses from CSV datasets without inventing missing fields."""
    if not datasets_dir or not os.path.isdir(datasets_dir):
        return
    if Course.query.count() > 0:
        return

    v2_path = os.path.join(datasets_dir, "coursera_course_dataset_v2_no_null.csv")
    v3_path = os.path.join(datasets_dir, "coursera_course_dataset_v3.csv")

    v3_by_title = {}
    if os.path.isfile(v3_path):
        df_v3 = pd.read_csv(v3_path, encoding="utf-8", on_bad_lines="skip")
        for _, row in df_v3.iterrows():
            title = str(row.get("Title", "")).strip()
            if not title or title.lower() == "nan":
                continue
            v3_by_title[title.lower()] = row

    rows_to_insert = []
    seen_titles = set()

    if os.path.isfile(v2_path):
        df_v2 = pd.read_csv(v2_path, encoding="utf-8", on_bad_lines="skip")
        for _, row in df_v2.iterrows():
            title = str(row.get("Title", "")).strip()
            if not title or title.lower() == "nan" or title.lower() in seen_titles:
                continue
            seen_titles.add(title.lower())

            org = str(row.get("Organization", "")).strip()
            skills_raw = str(row.get("Skills", "")).strip()
            skills_list = [s.strip() for s in skills_raw.split(",") if s.strip() and s.strip().lower() != "nan"]

            rating_val = None
            try:
                r_raw = row.get("Ratings")
                if pd.notna(r_raw):
                    rating_val = round(float(r_raw), 2)
            except (ValueError, TypeError):
                rating_val = None

            meta = str(row.get("Metadata", "")).strip()
            meta_parts = [p.strip() for p in meta.split("·") if p.strip()]
            difficulty = meta_parts[0] if len(meta_parts) >= 1 else None
            course_type = meta_parts[1] if len(meta_parts) >= 2 else None
            duration = meta_parts[2] if len(meta_parts) >= 3 else None

            review_count = str(row.get("Review counts", "")).strip() or None
            course_url = None
            students_enrolled = None
            description = None

            v3_row = v3_by_title.get(title.lower())
            if v3_row is not None:
                raw_url = v3_row.get("course_url")
                if pd.notna(raw_url) and str(raw_url).strip().startswith("http"):
                    course_url = str(raw_url).strip()

                raw_enrolled = v3_row.get("course_students_enrolled")
                if pd.notna(raw_enrolled) and str(raw_enrolled).strip().lower() != "nan":
                    students_enrolled = str(raw_enrolled).strip()

                raw_desc = v3_row.get("course_description")
                if pd.notna(raw_desc) and str(raw_desc).strip() and str(raw_desc).strip().lower() != "nan":
                    description = " ".join(str(raw_desc).split())

                raw_diff = v3_row.get("Difficulty")
                if pd.notna(raw_diff) and str(raw_diff).strip().lower() != "nan":
                    difficulty = str(raw_diff).strip()

                raw_type = v3_row.get("Type")
                if pd.notna(raw_type) and str(raw_type).strip().lower() != "nan":
                    course_type = str(raw_type).strip()

                raw_dur = v3_row.get("Duration")
                if pd.notna(raw_dur) and str(raw_dur).strip().lower() != "nan":
                    duration = str(raw_dur).strip()

                raw_rev = v3_row.get("Review Count")
                if pd.notna(raw_rev) and str(raw_rev).strip().lower() != "nan":
                    review_count = str(raw_rev).strip()

            rows_to_insert.append(
                Course(
                    title=title,
                    organization=org or "Coursera Partner",
                    skills_text=", ".join(skills_list),
                    skills_list_json=json.dumps(skills_list),
                    rating=rating_val,
                    review_count=review_count,
                    difficulty=difficulty,
                    course_type=course_type,
                    duration=duration,
                    course_url=course_url,
                    students_enrolled=students_enrolled,
                    description=description,
                    source_dataset="coursera_course_dataset_v2_no_null.csv + v3",
                )
            )
    elif v3_by_title:
        for title_low, row in v3_by_title.items():
            title = str(row.get("Title", "")).strip()
            skills_raw = str(row.get("Skills", "")).strip()
            skills_list = [s.strip() for s in skills_raw.split(",") if s.strip() and s.strip().lower() != "nan"]
            rating_val = None
            try:
                if pd.notna(row.get("Ratings")):
                    rating_val = round(float(row.get("Ratings")), 2)
            except (ValueError, TypeError):
                pass
            raw_url = row.get("course_url")
            raw_desc = row.get("course_description")
            rows_to_insert.append(
                Course(
                    title=title,
                    organization=str(row.get("Organization", "")).strip() or "Coursera Partner",
                    skills_text=", ".join(skills_list),
                    skills_list_json=json.dumps(skills_list),
                    rating=rating_val,
                    review_count=str(row.get("Review Count")).strip() if pd.notna(row.get("Review Count")) else None,
                    difficulty=str(row.get("Difficulty")).strip() if pd.notna(row.get("Difficulty")) else None,
                    course_type=str(row.get("Type")).strip() if pd.notna(row.get("Type")) else None,
                    duration=str(row.get("Duration")).strip() if pd.notna(row.get("Duration")) else None,
                    course_url=str(raw_url).strip() if pd.notna(raw_url) and str(raw_url).strip().startswith("http") else None,
                    students_enrolled=str(row.get("course_students_enrolled")).strip() if pd.notna(row.get("course_students_enrolled")) else None,
                    description=" ".join(str(raw_desc).split()) if pd.notna(raw_desc) and str(raw_desc).strip() else None,
                    source_dataset="coursera_course_dataset_v3.csv",
                )
            )

    if rows_to_insert:
        db.session.bulk_save_objects(rows_to_insert)


def seed_database(app):
    """Idempotently seed skills, sample jobs, Coursera courses, and initial admin/demo accounts."""
    # 1. Seed Skills
    skill_map = {}
    existing_skills = {s.normalized_name: s for s in Skill.query.all()}

    for item in SKILLS_CATALOG:
        norm = item["name"].strip().lower()
        if norm in existing_skills:
            skill_map[norm] = existing_skills[norm]
            continue
        skill = Skill(
            name=item["name"],
            normalized_name=norm,
            category=item["category"],
            aliases_json=json.dumps(item.get("aliases", [norm])),
            learning_resources_json=json.dumps(item.get("learning_resources", [])),
            description=item.get("description", ""),
        )
        db.session.add(skill)
        db.session.flush()
        skill_map[norm] = skill

    # 2. Seed Sample Jobs (idempotent by title + company_name so new categories like Power BI Developer get added)
    existing_job_keys = {
        (j.title.strip().lower(), j.company_name.strip().lower()) for j in Job.query.all()
    }
    for job_item in SAMPLE_JOBS:
        key = (job_item["title"].strip().lower(), job_item["company_name"].strip().lower())
        if key in existing_job_keys:
            continue
        job = Job(
            title=job_item["title"],
            company_name=job_item["company_name"],
            category=job_item["category"],
            location=job_item["location"],
            experience_level=job_item["experience_level"],
            salary_range=job_item["salary_range"],
            description=job_item["description"],
            is_sample=True,
            source="sample",
            is_active=True,
        )
        db.session.add(job)
        db.session.flush()

        for idx, req_skill_name in enumerate(job_item["skills"]):
            norm_skill = req_skill_name.strip().lower()
            skill_obj = skill_map.get(norm_skill)
            req = JobRequirement(
                job_id=job.id,
                skill_id=skill_obj.id if skill_obj else None,
                skill_name=skill_obj.name if skill_obj else req_skill_name,
                is_mandatory=(idx < 4),
                weight=1.2 if idx < 3 else 1.0,
            )
            db.session.add(req)

    # 3. Seed Coursera Courses from CSV datasets
    _seed_courses_from_datasets(app.config.get("DATASETS_DIR"))

    # 3. Seed Admin Account
    admin_email = app.config.get("ADMIN_EMAIL", "admin@resumeai.local").lower()
    admin_password = app.config.get("ADMIN_PASSWORD", "Admin@123")
    if not User.query.filter_by(email=admin_email).first():
        admin = User(
            full_name="System Administrator",
            email=admin_email,
            role="admin",
            location="Campus / Admin Portal",
            education_level="B.Sc. Computer Science",
            experience_years=3.0,
            target_role="Platform Administrator",
            bio="Built-in administrator account for managing jobs, categories, and system analytics.",
        )
        admin.set_password(admin_password)
        admin.interests = ["Machine Learning Engineer", "Data Analyst", "Full Stack Developer"]
        db.session.add(admin)

    # 4. Seed Demo Student User (for quick evaluator testing)
    demo_email = "student@resumeai.local"
    if not User.query.filter_by(email=demo_email).first():
        student = User(
            full_name="Aarav Sharma",
            email=demo_email,
            role="user",
            location="Mumbai, India",
            education_level="B.Sc. Computer Science",
            experience_years=0.5,
            target_role="Data Analyst",
            bio="Final-year B.Sc. Computer Science student passionate about Python, SQL, and Data Analytics.",
        )
        student.set_password("Student@123")
        student.interests = ["Data Analyst", "Python Developer", "Data Scientist"]
        db.session.add(student)

    db.session.commit()
