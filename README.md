# SpecPilot AI

**Turn unstructured client ideas into structured, professional software project documentation using AI.**

## 1. Overview

SpecPilot AI is an AI-powered requirements discovery and documentation assistant designed for small software development agencies, Business Analysts, Project Managers, and agency founders.

It helps convert initial client ideas into structured software requirements through an AI-driven clarification process.

## 2. Key Features

- User registration and login
- Project creation and management
- AI-powered project analysis
- Batch-based clarification questions
- Requirements consolidation
- Conflict and missing-information identification
- BRD generation
- Functional requirements generation
- User stories and acceptance criteria generation
- Document editing and management
- PDF and Word export

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.13 |
| Frontend | Streamlit |
| AI Engine | Google Gemini API |
| Database | Supabase PostgreSQL |
| Authentication | Supabase Auth |
| Document Export | python-docx, ReportLab |
| Data Validation | Pydantic |
| Testing | Pytest |
| Version Control | Git and GitHub |
| Deployment | Streamlit Community Cloud |

## 4. Project Structure

```text
specpilot-ai/
├── app.py
├── pages/
├── services/
├── prompts/
├── models/
├── utils/
├── tests/
├── requirements.txt
├── .gitignore
└── README.md
```

## 5. Development Status

- [x] Product concept and requirements
- [x] Technical architecture
- [x] Development environment setup
- [x] Initial Streamlit prototype
- [x] Basic project structure
- [ ] Authentication
- [ ] Database integration
- [ ] Gemini AI integration
- [ ] Requirements discovery workflow
- [ ] Document generation
- [ ] Testing and deployment

## 6. Project Objective

Build a practical AI-powered SaaS product that reduces manual requirements gathering and helps software agencies produce better project documentation.