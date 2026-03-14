try:
    from app.campaigns.celery_app import app
    print("Import successful")
except Exception as e:
    import traceback
    traceback.print_exc()
