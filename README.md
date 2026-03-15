# Personal Digital Portfolio (CMT120 CW2)

> *"Bridging the gap between QA Rigor and Dev Agility."*

A full-stack Flask web application designed with a dynamic dual-theme interface: a **"Hacker/Terminal"** dark mode for technical showcase and an **"Engineering/Blueprint"** light mode for professional presentation.

## Student Information
* **Student Name:** Yuhui Li
* **Student ID:** c2500000
* **Module:** CMT000 Fundamentals of Programming
* **Assessment:** Coursework 2 - Web Application 

---

##  Deployment (OpenShift)
** Live Website URL: 

---

## Key Features

### 1. Immersive UI/UX
* **Dynamic Theme Switching**: Toggles between a "Matrix Rain" canvas animation (Dark Mode) and an animated "Engineering Grid" (Light Mode). State is persisted via LocalStorage.
* **Terminal Aesthetic**: All interactive elements in Dark Mode mimic a Linux command-line interface (e.g., `sudo login`, `vim edit`, `rm -rf`).

### 2. Role-Based Access Control (RBAC)
* **Admin (Root)**: Full access to the "ROOT Console" (`/admin`), capable of initializing projects, deleting entries, and managing blog posts.
* **User**: Can view content, register, login, and manage their own blog posts.
* **Guest**: Read-only access to public pages (Home, CV, Projects).
* **Security**: Routes are protected via `@login_required` decorators and server-side permission checks (preventing URL manipulation attacks).

### 3. Backend Engineering
* **Raw SQL Implementation**: Uses pure SQLite3 with a DAO (Data Access Object) pattern to demonstrate fundamental database understanding (no ORM used).
* **Secure Coding**: Implements `Werkzeug` password hashing and `Flask-WTF` CSRF protection.
* **Robust Testing**: Integrated `pytest` suite covering functional workflows and security boundaries (SQL Injection defense, Privilege Escalation prevention).

## References & Acknowledgements
* **In accordance with academic integrity guidelines, the following external resources and tools were used:

### 1. External Libraries
* **Bootstrap 5.3.2: Used for the responsive grid system and base UI components. (https://getbootstrap.com/docs/5.3/)

* **FontAwesome 6.4.0: Used for iconography (e.g., terminal icons). (https://fontawesome.com/)

* **JetBrains Mono: Used as the primary monospace font for the coding aesthetic. (https://www.jetbrains.com/lp/mono/)

### 2. Code Citations & Adaptations
* **Matrix Rain Animation (main.js): The HTML5 Canvas logic for the falling characters effect was adapted from standard canvas tutorials and refined with AI assistance to fit the theme color variables.

* **Engineering Grid Background (style.css): The CSS linear-gradient animation pattern for the light mode was generated with AI assistance.

* **Test Suite Configuration (conftest.py): The pytest fixture setup for mocking the SQLite connection and handling session cleanup was implemented based on pytest-flask documentation and AI-assisted refactoring for Windows compatibility.

### 3. AI Assistance Declaration
* **Tools Used: ChatGPT / Gemini.

* **Scope of Use: Used for debugging CSS z-index layering issues, refactoring models.py to prevent database connection leaks, and generating the initial boilerplate for the pytest security test cases.

* **Verification: All AI-generated code snippets have been reviewed, tested, and integrated manually by the author.

© 2026 Yuhui Li. All Rights Reserved.

---

## Project Structure
```text
/root
  ├── portfolio_lib/           # Main Source Code
  │     ├── static/            # CSS, JS
  │     ├── templates/         # HTML Jinja2 Templates
  │     ├── app.py             # Flask Application Entry
  │     ├── models.py          # Data Access Objects (DAO)
  │     └── database.py        # Database Initialization
  │
  ├── tests/                   # Automated Test Suite
  │     ├── conftest.py        # Test Fixtures & Environment Setup
  │     ├── test_functional.py # Business Logic Tests
  │     └── test_security.py   # Security & RBAC Tests
  │
  ├── requirements.txt         # Dependency List
  └── README.md                # Documentation