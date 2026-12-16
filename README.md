# 🎓 Enterprise PDF Assessment & Exam Portal

A cloud-ready, zero-exposure examination and assessment platform built with Python and Streamlit that converts any multi-page MCQ PDF into a secure, paginated online test—keeping answer keys isolated on the server until submission.

## About

**Enterprise PDF Assessment & Exam Portal** automates the end-to-end exam lifecycle for institutions, training academies (such as NCC/NSS), and corporate assessments. Administrators upload or select question bank PDFs stored in GitHub, extract and verify questions across overlapping page chunks, assign authorized student Roll Numbers (which act as private login passwords), and monitor real-time gradebooks with IST timestamps. Students experience a distraction-free, paginated exam interface where answers never reach the browser until a choice is locked in or the exam is submitted.

Built and maintained by **[Appala Srinivas Tanakala (@SRINIVASTA)](https://github.com/SRINIVASTA)** ([Tanakala AI Solutions](https://srinivasta.github.io)), this repository houses a modular role-based Streamlit console, a zero-API overlapping-chunk PDF parser, persistent GitHub REST storage, and custom dark-mode UI styling.

## Modules in this Repo

| Module | Description |
| :--- | :--- |
| `app/main.py` | Main Streamlit entry point with role-based sidebar navigation, unified Admin/Student session logout, and custom theme injection. |
| `app/config.py` | Central configuration loader managing environment variables, Streamlit Secrets, chunk sizes (`5 pages`), and page overlap (`1 page`). |
| `app/core/schemas.py` | Pydantic v2 data models enforcing strict separation between `PublicQuiz` (browser-safe) and `PrivateAnswerKey` (server-only). |
| `app/core/pdf_extractor.py` | PyMuPDF (`fitz`) extractor that reads digital PDFs page-by-page into overlapping chunks so questions split across page breaks stay intact. |
| `app/core/llm_parser.py` | Zero-API, offline Regex extraction engine that detects section headers, question stems, options, and answers with automatic deduplication. |
| `app/core/quiz_engine.py` | Server-side assessment engine handling section filtering, question shuffling, and response grading. |
| `app/core/security.py` | Constant-time (`hmac.compare_digest`) Admin password verification against Streamlit Secrets. |
| `app/services/storage_service.py` | GitHub REST API persistence layer for reading repo PDFs, storing split public/private quiz JSONs, and managing student Roll Number assignments. |
| `app/services/db_service.py` | Persistent CSV gradebook logger recording student attempts with Indian Standard Time (`Asia/Kolkata`) start/end timestamps and duration. |
| `app/ui/admin_portal.py` | Password-protected Admin console to parse repo/uploaded PDFs, preview hidden keys, assign Roll Number passwords, and export CSV results. |
| `app/ui/student_portal.py` | Roll-Number-gated student test console featuring custom pagination (`5–50` questions/page), countdown timer, and optional Instant Practice Mode. |
| `app/ui/theme.py` | Custom `#0b0f19` dark-slate CSS, cyan vertical scrollbar, floating scroll-to-top button, and responsive portfolio footer. |

## Repository Structure

```text
enterprise-pdf-quiz/
├── .streamlit/
│   └── config.toml                    # Dark theme, 200MB upload limit, & XSRF protection
├── app/
│   ├── core/
│   │   ├── llm_parser.py              # Zero-API overlapping-chunk MCQ & section parser
│   │   ├── pdf_extractor.py           # PyMuPDF page-by-page overlapping text extractor
│   │   ├── quiz_engine.py             # Section filtering, shuffling, & server-side grading
│   │   ├── schemas.py                 # Pydantic models (PublicQuiz vs. PrivateAnswerKey)
│   │   └── security.py                # Constant-time Admin password authentication
│   ├── services/
│   │   ├── db_service.py              # Persistent IST gradebook logger (GitHub CSV)
│   │   └── storage_service.py         # GitHub REST persistence & repo PDF loader
│   ├── ui/
│   │   ├── admin_portal.py            # Admin dashboard: publish PDFs, assign rolls, view scores
│   │   ├── student_portal.py          # Student exam interface: Roll login, pagination, review
│   │   └── theme.py                   # Dark UI styling, vertical scrollbar, & brand footer
│   ├── config.py                      # App constants & secret loaders
│   └── main.py                        # Main Streamlit console & sidebar logout controller
├── pdfs/                              # Question bank PDFs stored in private repository
├── src/
│   └── ui_components.py               # Standalone Plotly KPI & audit table visual components
├── LICENSE                            # MIT License
├── README.md
└── requirements.txt                   # Python dependencies
```

### Architecture & Workflow

```mermaid
flowchart TD
    subgraph Admin_Layer["Admin Provisioning Layer"]
        A["Admin Login<br>(ADMIN_PASSWORD)"] e1@-->|"Select Repo PDF / Upload"| B["pdf_extractor.py<br>5-Page Overlapping Chunks"]
        B e2@-->|"Raw Page Text"| C["llm_parser.py<br>Section Tagging & Deduplication"]
        C e3@-->|"Split & Encrypt"| D["storage_service.py<br>GitHub REST Persistence"]
        D e4@-->|"Browser-Safe"| E["data/quizzes/*_public.json"]
        D e5@-->|"Server-Only"| F["data/quizzes/*_private.json"]
        A e6@-->|"Assign Roll No & Exams"| G["data/config/allowed_students.json"]
    end

    subgraph Student_Execution_Layer["Student Assessment Layer"]
        H["Student Portal<br>(Roll Number Password)"] e7@-->|"Verify Roll & Assigned Exam"| G
        G e8@-->|"Load Questions Only"| E
        E e9@-->|"Paginated UI (10/page)"| I["student_portal.py<br>Timer & Instant/Final Grading"]
    end

    subgraph Grading_Audit_Layer["Server-Side Grading & IST Logging"]
        I e10@-->|"Submitted Choices"| J["quiz_engine.py<br>Server-Side Verification"]
        F e11@-->|"Compare Answer Key"| J
        J e12@-->|"IST Start/End Timestamps"| K["db_service.py<br>data/results/student_results.csv"]
    end

    e1@{ animate: true }
    e2@{ animate: true }
    e3@{ animate: true }
    e4@{ animate: true }
    e5@{ animate: true }
    e6@{ animate: true }
    e7@{ animate: true }
    e8@{ animate: true }
    e9@{ animate: true }
    e10@{ animate: true }
    e11@{ animate: true }
    e12@{ animate: true }
```

### Key Capabilities

* **Zero-Exposure Answer Security:** Answer keys are stripped during parsing and stored separately in `*_private.json` on the server—never sent to the student's browser DOM before submission.
* **Cross-Page Split & Multi-Section Support:** Overlapping page chunks (`5 pages` with `1-page` overlap) ensure questions split across page boundaries remain intact while preserving section headers (e.g., `PART I – NCC`, `PART II – NSS`).
* **Roll-Number-as-Password Access Control:** Students enter their authorized Roll Number in a masked password field to unlock only the specific exam(s) assigned to them by the Admin.
* **Paginated Exam Engine & IST Audit Logs:** Supports large 200+ question banks with configurable page sizes (`5–50` per page), countdown timers, and automatic IST (`Asia/Kolkata`) start/end time logging.

## Installation & Local Setup

### 1. Clone the repository

```bash
git clone https://github.com
cd enterprise-pdf-quiz
```

### 2. Set up Python environment

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Secrets

Create `.streamlit/secrets.toml` locally (or add these in **Streamlit Community Cloud → Settings → Secrets**):

```toml
ADMIN_PASSWORD = "YourStrongAdminPassword"
GITHUB_TOKEN = "ghp_your_personal_access_token"
GITHUB_REPO = "SRINIVASTA/enterprise-pdf-quiz"
```

### 4. Launch the application

```bash
streamlit run app/main.py
```

Open your browser and navigate to `http://localhost:8501`.

## License

This repository is licensed under the MIT License — Copyright (c) 2026 **[Appala Srinivas Tanakala (SRINIVASTA)](https://github.com/SRINIVASTA)**. See the [LICENSE](LICENSE) file for details.

## ⭐ Support & Contribution

If you clone, test, or build upon this repository, please consider giving it a **Star (⭐)** on GitHub—it helps others discover the project and supports continued development.

* **Found a bug or have an idea?** Open an [Issue](https://github.com).
* **Want to improve the code?** Feel free to **Fork** this repository and submit a Pull Request.

---

* **Lead Architect & Developer:** [Srinivasta](https://github.com/SRINIVASTA)

### 🌐 Let’s Connect

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/srinivas-t-a-557637119/)
[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)](https://www.kaggle.com/srinivasta)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:tasrinivass@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/SRINIVASTA)
[![Website](https://img.shields.io/badge/Website-000000?style=for-the-badge&logo=website&logoColor=white)](https://srinivasta.github.io)

💡 *Engineered with zero-exposure server-side answer isolation and automated PDF digitization to deliver secure, scalable assessments.*
