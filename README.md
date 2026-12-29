# IDCVS - Integrated Digital Citizenship Verification System

IDCVS is a Django-based web application designed to digitize and streamline the citizenship application and verification workflow in Nepal.

The system provides separate dashboards and role-based workflows for citizens, Ward Officers, DAO Officers, and System Administrators.

## Key Features

- **Citizen Portal:** Registration, application submission, profile management, and application tracking.
- **Ward Verification:** Ward Officers can review and verify applications.
- **DAO Management:** DAO Officers can review applications, approve or reject them, and manage citizenship issuance.
- **Appointment Management:** Appointment booking with available time slots and capacity management.
- **OCR-Based Document Verification:** Image quality assessment, document validation, and text extraction using Tesseract OCR.
- **Application Tracking:** Track application progress through different verification stages.
- **Admin Dashboard:** System administration, application analytics, and audit history.
- **Notifications and Reminders:** Application-related notifications and appointment reminders.

## Application Workflow

```text
Citizen Registration
        |
        v
Submit Citizenship Application
        |
        v
Ward-Level Verification
        |
        v
DAO-Level Review
        |
        v
Approve / Reject Application
        |
        v
Appointment Booking
        |
        v
Citizenship Issuance
```

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Django |
| Database | PostgreSQL |
| Frontend | HTML, CSS, JavaScript |
| Analytics | Chart.js |
| Image Processing | OpenCV |
| OCR | Tesseract OCR, Pytesseract |
| Background Tasks | APScheduler |

## Project Structure

```text
IDCVS/
|-- apps/
|   |-- accounts/
|   |-- admin_dashboard/
|   |-- citizens/
|   |   |-- ocr/
|   |-- dao/
|   |-- ward/
|-- config/
|-- static/
|   |-- css/
|   |-- images/
|   |-- js/
|-- templates/
|-- .env.example
|-- .gitignore
|-- manage.py
|-- requirements.txt
```

## Getting Started

### Prerequisites

- Python 3.10 or compatible version
- PostgreSQL
- Tesseract OCR
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Manu2061/IDCVS.git
cd IDCVS
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local `.env` file:

```powershell
Copy-Item .env.example .env
```

Update `.env` with your own Django secret key, PostgreSQL credentials, and email configuration.

**Never upload your actual `.env` file to GitHub.**

### 5. Configure PostgreSQL

Create a PostgreSQL database and configure its name, username, password, host, and port in `.env`.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

## Security and Privacy

- Credentials are managed through environment variables.
- Uploaded media and private OCR test documents are excluded from the repository.
- Never use real citizenship documents or personal identity information in public demonstrations.

## Project Status

This project is developed as an individual academic project for learning, demonstration, and further development.

It is not an official Nepal Government citizenship service.

## Author

**Manu Saru Magar**

- GitHub: https://github.com/Manu2061
- Project Repository: https://github.com/Manu2061/IDCVS