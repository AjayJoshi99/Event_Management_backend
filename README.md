# Event Booking & Notification System

### Run celery app : celery -A app.core.celery_setup:celery_app worker

### Run redis server : 
    
    docker run -d -p 6379:6379 redis

    docker run --name redis redis:latest