# HireTrack – AI-Powered Job Search & Recruitment Platform

HireTrack is an AI-powered job search and recruitment research platform designed to simplify the job-hunting process. It analyzes resumes, extracts candidate skills and qualifications, identifies suitable job opportunities, and helps candidates discover relevant career opportunities based on their preferences.

## Key Features

- **Resume Analysis:** Upload PDF or DOCX resumes and automatically extract candidate information, education, experience, projects, and technical skills.
- **AI-Powered Job Matching:** Identify suitable job roles based on candidate qualifications and skills.
- **Personalized Job Preferences:** Set preferred job location and minimum expected salary.
- **Job Search:** Discover opportunities from recruitment platforms and company career pages.
- **Job Verification:** Categorize job listings based on their verification status.
- **Job Ranking:** Score and rank opportunities based on skill alignment, experience, responsibilities, and salary suitability.
- **Analytics Dashboard:** View job-search insights and opportunity statistics.
- **Excel Reports:** Export candidate profiles, job opportunities, rankings, and analytics.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Database | SQLite |
| AI Integration | OpenAI API |
| Data Processing | Pandas |
| Resume Processing | PyMuPDF, python-docx |
| Web Research | Requests, BeautifulSoup |
| Reports | OpenPyXL, Excel |

## Project Structure

```text
HireTrack/
│
├── accounts/
├── analytics/
├── candidates/
├── config/
├── job_matching/
├── job_preferences/
├── job_search/
├── job_sources/
├── reports/
├── resume_analysis/
├── templates/
├── static/
├── verification/
│
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/sampadadhande26/Hire-track-web.git
cd Hire-track-web
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference and add the required API credentials.

Never upload your actual API keys to GitHub.

### 5. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Run the Development Server

```bash
python manage.py runserver
```

Open your browser at:

```text
http://127.0.0.1:8000/
```

## Project Objective

The main objective of HireTrack is to reduce manual effort in job searching by combining resume analysis, intelligent job matching, recruitment research, and data-driven insights in one platform.

## Future Enhancements

- More recruitment platform integrations.
- Advanced AI-based candidate-job recommendations.
- Real-time job availability verification.
- Improved analytics and reporting.
- Cloud deployment and scalability.

## Author

**Sampada Dhande**

BE Artificial Intelligence and Machine Learning

GitHub: https://github.com/sampadadhande26

---

*HireTrack – Making Job Discovery Smarter and More Efficient.*
