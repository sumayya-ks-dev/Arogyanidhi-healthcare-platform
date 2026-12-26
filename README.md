# Arogyanidhi – Medical Assistance Platform

## About the Project

Arogyanidhi is a web-based medical assistance platform developed using Python and Django. It aims to connect financially struggling patients who require medical assistance with contributors willing to support them.

The platform provides a digital environment for patients to request assistance, contributors to provide support, and Local Body Staff to participate in the assistance process.

## Main Modules

### 1. Patient
- Register and manage patient information.
- Submit medical assistance requests.
- Access relevant platform features.

### 2. Contributor
- Register as a contributor.
- View and support eligible assistance requests.

### 3. Local Body Staff
- Participate in the patient assistance verification process.
- Access relevant patient information and staff functions.

### 4. Admin
- Uses Django's built-in Admin Panel for administrative management.
- A customised administration dashboard may be considered as a future improvement.

## Technologies Used

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Django
- **Database:** SQLite
- **Development Environment:** Visual Studio Code
- **Version Control:** Git and GitHub

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sumayya-ks-dev/-Arogyanidhi-healthcare-platform.git
cd -Arogyanidhi-healthcare-platform
```

### 2. Create and activate a virtual environment

```bash
python -m venv env
env\Scripts\activate
```

### 3. Install dependencies

Install Django and the additional packages used by the project, including ReportLab.

### 4. Configure the Django secret key

Create a local `private_secret.txt` file in the repository root containing a newly generated secret key. Do not upload this file to GitHub.

### 5. Run database migrations

```bash
cd arogyanidhi
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Database

The project currently uses SQLite as its database and Django's ORM for database operations.

## Future Improvements

- Develop a customised administrative dashboard.
- Improve the user interface and user experience.
- Enhance application security and access management.

## Author

**Sumayya K S**

GitHub: https://github.com/sumayya-ks-dev