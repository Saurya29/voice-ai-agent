from app.campaigns.celery_app import app as celery_app
import app.campaigns.tasks
print("Registered Tasks:")
for task in sorted(celery_app.tasks.keys()):
    print(f" - {task}")
