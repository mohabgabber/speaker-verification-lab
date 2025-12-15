import multiprocessing
wsgi_app = "core.wsgi:application"
workers = multiprocessing.cpu_count() * 2 + 1
bind = "0.0.0.0:8000"
accesslog = "/app/gunicorn_access.log"
errorlog = "/app/gunicorn_error.log"
pidfile = "/app/gunicorn_pid.log"
capture_output = True
daemon = False
