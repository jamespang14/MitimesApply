import json
import sys
import os
from pathlib import Path
import requests

def load_env():
    """Simple helper to load .env file into os.environ."""
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                if line.strip() and not line.startswith("#"):
                    key, value = line.strip().split("=", 1)
                    os.environ[key] = value

load_env()

APPLICATION = {
    "name": os.getenv("NAME", "James Pang"),
    "email": os.getenv("EMAIL", "james@gmail.com"),
    "job_title": "Mobile & Full-stack Engineer",

    # Set to True on your final submission attempt
    "final_attempt": True,

    # Personal attributes, experience, and why MiTimes should hire James
    "extra_information": {
        "summary": (
            "Full-stack & Mobile Engineer who thrives at the intersection of mobile performance "
            "and scalable backend architecture. Most recently led the high-stakes transition of the "
            "Worksafe Guardian platform from an external agency to a high-performing in-house team, "
            "maintaining a 99% crash-free rate for thousands of daily users. "
            "Australian Citizen based in Adelaide, SA (open to relocate). "
            "Fluent in English, Mandarin & Cantonese."
        ),
        "contact": {
            "phone": os.getenv("PHONE", "000"),
            "location": os.getenv("LOCATION", "Adelaide SA 5000, Australia"),
            "citizenship": "Australian Citizen",
            "open_to_relocate": True,
            "linkedin": "https://linkedin.com/in/james-pang-01403b14a",
            "github": "https://github.com/jamespang14"
        },
        "skills": [
            "Mobile Development", "Full-Stack Development", "API Design",
            "CI/CD", "Security", "Agile Collaboration", "Wireframing",
            "Test Automation", "AI Integration"
        ],
        "tech_stack": {
            "mobile": [
                "Kotlin", "Swift", "Flutter", "Objective-C", "Java",
                "Jetpack Compose", "SwiftUI", "UIKit", "XML", "Gradle"
            ],
            "backend": [
                "Python (FastAPI, Flask)", "Node.js (Express)", ".NET", "PHP (Yii2, Laravel)"
            ],
            "frontend": [
                "React", "TypeScript", "JavaScript", "HTML/CSS"
            ],
            "devops_and_cloud": [
                "AWS", "Azure DevOps", "Docker", "GitHub Actions",
                "Git", "Sentry", "SonarQube", "Fastlane"
            ],
            "databases": ["PostgreSQL", "MySQL"]
        },
        "experience": [
            {
                "role": "Lead Mobile Developer",
                "company": "Ideagen – Worksafe Guardian (iOS & Android)",
                "period": "Jul 2023 – Present",
                "highlights": [
                    "Achieved 99% crash-free & ANR-free sessions by refactoring legacy Android (Java→Kotlin) and iOS (Obj-C→Swift) for a life-critical lone-worker safety app with thousands of active users.",
                    "Led transition of mobile development from external agency to in-house team; defined architecture, hiring, onboarding, and release processes.",
                    "Evolved 80% manual regression test script into XCUITest/Espresso automated testing suites.",
                    "Overhauled geofencing engine delivering sub-50m accuracy under real-world conditions (battery & background restrictions).",
                    "Reduced API traffic by 50% and manual QA effort by 60% via network optimisation and UI automation.",
                    "Designed & shipped SSO, Firebase Cloud Messaging, Siri Shortcuts/Google Assistant hands-free alerting, and global localisation (AU + US).",
                    "Implemented CI/CD pipeline (GitHub Actions + Fastlane + SonarQube) enabling reliable production releases."
                ]
            },
            {
                "role": "Full-stack Software Engineer",
                "company": "Beston Global Foods",
                "period": "2020 – 2023",
                "highlights": [
                    "Designed and delivered Oziris – end-to-end food/pharma traceability platform (Flutter mobile + FastAPI backend + React dashboards + Azure DevOps).",
                    "Migrated legacy PHP/Yii2 codebase to Python FastAPI on Azure, improving performance and enabling AI/ML integration.",
                    "Built and productionised Halal meat & nutraceutical classification models (.NET + Python + NIR hardware integration).",
                    "Replaced fragmented native codebases with a single Flutter scanning app (iOS + Android)."
                ]
            }
        ],
        "education": [
            {
                "degree": "Master of Computing & Innovation",
                "institution": "University of Adelaide",
                "year": 2020,
                "gpa": "6.0 / 7.0"
            },
            {
                "degree": "Bachelor of Economics",
                "institution": "University of Queensland",
                "year": 2018
            }
        ],
        "why_hire_me": (
            "I bring a rare combination of deep mobile expertise (iOS & Android) and full-stack capability, "
            "proven in genuinely high-stakes production environments. At Worksafe Guardian I owned an entire "
            "platform used daily by lone workers whose safety depended on its reliability — that responsibility "
            "sharpened my instincts for quality, performance, and operational discipline. "
            "I'm energised by MiTimes' mission to modernise media technology in Australia, and I'd love to "
            "bring my experience building robust, user-centric products to your team."
        )
    }
}

SECRET_URL  = "https://au.mitimes.com/careers/apply/secret"
APPLY_URL   = "https://au.mitimes.com/careers/apply"


def fetch_auth_token() -> str:
    """GET the secret endpoint and return the Authorization value."""
    print(f"[1] Fetching authorization token from: {SECRET_URL}")
    response = requests.get(SECRET_URL, timeout=15)
    print(f"    Status : {response.status_code}")

    # Try to extract the token – handle both plain text and JSON responses
    try:
        data = response.json()
        # Common key names; adjust if the API uses something different
        token = (
            data.get("result")
        )
        if not token:
            # Fall back to the raw body if we can't find a recognised key
            token = response.text.strip()
            print(f"    Warning: Could not find a known token key in JSON. Using raw body.")
    except ValueError:
        token = response.text.strip()

    if not token:
        print("    ERROR: Authorization token is empty. Aborting.")
        sys.exit(1)

    print(f"    Token  : {token[:40]}{'...' if len(token) > 40 else ''}")
    return token


def submit_application(token: str) -> None:
    """POST the application payload to the careers endpoint."""
    headers = {
        "Authorization": token,
        "Content-Type": "application/json",
    }

    payload = {
        "name":              APPLICATION["name"],
        "email":             APPLICATION["email"],
        "job_title":         APPLICATION["job_title"],
        "final_attempt":     APPLICATION["final_attempt"],
        "extra_information": APPLICATION["extra_information"],
    }

    print(f"\n[2] Submitting application to: {APPLY_URL}")
    print(f"    Payload:\n{json.dumps(payload, indent=4)}\n")

    response = requests.post(APPLY_URL, headers=headers, json=payload, timeout=15)

    print("─" * 50)
    print(f"HTTP Status : {response.status_code} {response.reason}")
    print("Response Body:")
    try:
        print(json.dumps(response.json(), indent=4))
    except ValueError:
        print(response.text)
    print("─" * 50)


if __name__ == "__main__":
    token = fetch_auth_token()
    submit_application(token)
