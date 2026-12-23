# HireTrack Setup Script
# Run this script in PowerShell from the project directory

$VENV_PY = 'c:\Users\Sampa\OneDrive\Desktop\Hire track\venv\Scripts\python.exe'

Write-Host "=== HireTrack Setup ===" -ForegroundColor Green

# Clean install Django
Write-Host "Installing Django 5.1.4..." -ForegroundColor Cyan
& $VENV_PY -m pip install --force-reinstall Django==5.1.4

# Install other dependencies
Write-Host "Installing remaining dependencies..." -ForegroundColor Cyan
& $VENV_PY -m pip install djangorestframework==3.15.2 django-environ==0.11.2 dj-database-url==2.2.0 Pillow==10.4.0 PyMuPDF==1.24.6 python-docx==1.1.0 openpyxl==3.1.5 pandas==2.2.3 requests==2.31.0 beautifulsoup4==4.12.3 openai==1.40.0 python-decouple==3.8 celery==5.4.0 redis==5.0.1

# Run Django migrations
Write-Host "Running Django migrations..." -ForegroundColor Cyan
& $VENV_PY manage.py makemigrations accounts candidates resume_analysis job_preferences job_search job_sources job_matching verification analytics reports
& $VENV_PY manage.py migrate

Write-Host "Setup complete!" -ForegroundColor Green
Write-Host "To start the server, run:" -ForegroundColor Yellow
Write-Host "  & '$VENV_PY' manage.py runserver" -ForegroundColor Yellow