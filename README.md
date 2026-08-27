# Campus Complaint System

A simple Flask-based campus complaint management system.

## Run locally

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Demo accounts

- Student: `student` / `student123`
- Staff: `staff` / `staff123`
- Admin: `admin` / `admin123`

## Render

Build command:
`pip install -r requirements.txt`

Start command:
`gunicorn app:app`
