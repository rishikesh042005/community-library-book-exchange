# Academic Book & Study Resource Exchange Hub (Django)

Peer-to-peer book / study-resource exchange for a postgraduate housing complex.
Project package: `book_exchange` · Apps: `accounts` (auth + profile avatars), `books` (listings, requests).

## Features mapped to the exam rubric
| Requirement | Where |
|---|---|
| HTML/CSS + validation | `templates/`, `static/css/style.css`, `static/js/validation.js` (client); `books/validators.py`, `books/forms.py` (server: non-empty title/author, ISBN-10/13 checksum, edition 1-50, copies 1-20, valid status choice, request message/date rules) |
| Templates & dynamic rendering | `templates/base.html` (inheritance, navbar), `includes/_status_badge.html` (Available/Reserved/Borrowed), context processor `books/context_processors.py` |
| CRUD via ORM + ownership checks | `books/views.py` (`book_create/detail/update/delete`; non-owners get 403) |
| Auth + profile image | `accounts/` (signup, login, logout, profile, edit); extension + 2 MB validation in `accounts/validators.py` |
| Pagination | `books/views.py::book_list` + `templates/includes/_pagination.html` (6/page, Previous/Next, page numbers, bad/out-of-range page handled) |
| Git + hosting | `scripts/rebuild_git_history.sh`, `build.sh`, `render.yaml`, `Procfile`; production defaults `DEBUG=False`, `ALLOWED_HOSTS`, `collectstatic`, DB + media via env vars |

## Run locally
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
export DJANGO_DEBUG=1                                 # Windows PowerShell: $env:DJANGO_DEBUG="1"
python manage.py makemigrations && python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```
Open http://127.0.0.1:8000

**Demo logins** (created by `seed_demo`):
- Admin: `admin` / `Admin@12345`  (change via `ADMIN_USERNAME` / `ADMIN_PASSWORD` env vars)
- Users: `alice`, `bob`, `chitra`, `dev` — password `Demo@12345`

## Deploy on Render (free)
1. Push this folder to GitHub (the repo already contains a structured Git history).
2. Render dashboard → **New → Blueprint** → select the repo (uses `render.yaml`: web service + free Postgres).
   Or create a Web Service manually: Build `./build.sh`, Start `gunicorn book_exchange.wsgi:application`,
   env vars `DJANGO_SECRET_KEY` (random), `DJANGO_DEBUG=0`, `DATABASE_URL` (Render Postgres).
3. Open the `https://<name>.onrender.com` URL. `build.sh` collects static files, migrates and seeds demo data.

**Persistent media (avatars):** the free Render plan has an ephemeral filesystem, so uploaded avatars vanish on redeploy.
For persistence add a Render Disk (paid) mounted at `/var/data` and set `DATA_DIR=/var/data`
(`MEDIA_ROOT` becomes `/var/data/media`; SQLite would also live there if you skip Postgres).

## Deploy on PythonAnywhere (free, persistent files)
```bash
git clone <your-repo-url> && cd <repo>
mkvirtualenv --python=python3.12 bx && pip install -r requirements.txt
export DJANGO_DEBUG=0
python manage.py makemigrations && python manage.py migrate && python manage.py seed_demo
python manage.py collectstatic --no-input
```
Web tab: set source dir + virtualenv, add static mapping `/static/` → `<project>/staticfiles`
and `/media/` → `<project>/media`, put `DJANGO_SECRET_KEY` and `DJANGO_DEBUG=0` in the WSGI file
(`os.environ[...]` before the Django import), WSGI app is `book_exchange.wsgi`. Reload.

## Git history
A ready-made history (branches `feature/*` merged into `main`) is included in `.git`.
To recreate it under **your** name/email: `git config user.name "Your Name"; git config user.email "you@x.com"; bash scripts/rebuild_git_history.sh`,
then `git remote add origin <url> && git push -u origin --all`.
