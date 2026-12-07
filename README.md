# Amenify AI Support Bot

A Django-based support bot application (project module: `support`) with templates/config and deployment files for containerized or Render-based deployment.

## What it does

- Runs a Django web application (`manage.py`, `support/` project package).
- Includes HTML templates (`templates/`) and configuration files (`config/`).
- Includes deployment artifacts (`Dockerfile`, `Procfile`, `render.yaml`, `.env.example`).

The exact bot behavior (channels, AI provider integration, support workflows) is implemented in the Django app code under `support/` and related modules.

## Tech stack

- Python
- Django (Django project structure via `manage.py`)
- Docker / Render deployment files

## Project layout

- `manage.py` – Django management entry point
- `support/` – Django project/app code
- `templates/` – HTML templates
- `config/` – configuration assets
- `requirements.txt` – Python dependencies
- `Dockerfile`, `Procfile`, `render.yaml` – deployment configuration

## Setup

### Prerequisites

- Python 3.x

### Install

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Configure

```bash
copy .env.example .env
```

Set required environment variables (Django settings, secrets, and any bot/provider keys used by the code).

### Initialize DB (if applicable)

```bash
python manage.py migrate
```

## Run

```bash
python manage.py runserver
```

## Usage example

Open the local server in a browser:

```text
http://127.0.0.1:8000/
```

(Exact routes/endpoints depend on the Django URL configuration in `support/`.)
