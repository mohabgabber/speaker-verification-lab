#!/bin/bash
django_apps=("application")    

echo "Running Main Makemigrations"
python manage.py makemigrations --noinput ${django_apps[@]}
echo "Migrating Changes To The Site"
python manage.py migrate

if [ "$1" = "dev" ]; then
    echo "Setting DEBUG to True"
    export DEBUG=true
    echo "Running Development Server"
    python manage.py runserver 0.0.0.0:8000
elif [ "$1" = "prod" ]; then
    echo "Collecting Static Files"
    python manage.py collectstatic --clear --noinput
    
    echo "Running Production Server"
    python manage.py runserver 0.0.0.0:8000
fi