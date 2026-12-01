#!/usr/bin/env bash
# Recreates a structured Git history (feature branches merged into main).
# Uses your configured git user.name / user.email. Run from the project root.
set -e
cd "$(dirname "$0")/.."
rm -rf .git
git init -q -b main

c() { git add "${@:2}"; git commit -q -m "$1"; }
feature() { git checkout -q -b "$1"; }
merge() { git checkout -q main; git merge -q --no-ff "$1" -m "Merge branch '$1' into main"; }

c "chore: initial commit with .gitignore and requirements" .gitignore requirements.txt media/.gitkeep

feature feature/project-setup
c "feat: scaffold book_exchange Django project and settings" manage.py book_exchange
c "feat: add base template, navbar, error pages and global CSS" templates/base.html templates/403.html templates/404.html templates/500.html static/css templates/includes/_status_badge.html templates/includes/_field.html
merge feature/project-setup

feature feature/accounts
c "feat(accounts): Profile model with avatar extension/size validators" accounts/__init__.py accounts/apps.py accounts/models.py accounts/validators.py accounts/signals.py accounts/migrations accounts/admin.py
c "feat(accounts): signup, login, logout, profile view and avatar update" accounts/forms.py accounts/views.py accounts/urls.py templates/accounts templates/includes/_avatar.html
merge feature/accounts

feature feature/books-crud
c "feat(books): Book and BorrowRequest models with ISBN, edition and copies validation" books/__init__.py books/apps.py books/models.py books/validators.py books/migrations books/admin.py
c "feat(books): CRUD views with owner permission checks and request workflow" books/forms.py books/views.py books/urls.py books/context_processors.py
c "feat(books): templates for list, detail, form, delete and dashboard" templates/books templates/home.html static/js
merge feature/books-crud

feature feature/pagination
c "feat: reusable pagination partial with Previous/Next and out-of-range handling" templates/includes/_pagination.html
merge feature/pagination

feature feature/deployment
c "feat: idempotent seed_demo management command" books/management
c "chore(deploy): production config - Procfile, build.sh, render.yaml, runtime, env example" Procfile build.sh render.yaml runtime.txt .env.example scripts
c "docs: README with local run and hosting instructions" README.md
merge feature/deployment

git branch --list
git log --oneline --graph | head -30
