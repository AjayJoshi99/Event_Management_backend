# Event Booking & Notification System

### Run celery app : 
    
    celery -A app.core.celery_setup:celery_app worker

### Run redis server : 
    
    docker run -d -p 6379:6379 redis

    docker run --name redis redis:latest

### Run testfiles :

    python -m pytest app/tests/test_admin_routes.py

    python -m pytest app/tests/test_auth.py

    pytest --cov=app

