#!/bin/bash
celery -A schoolproject worker --loglevel=info &
python manage.py migrate
python manage.py runserver
