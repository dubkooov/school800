from django.utils import timezone
from celery import shared_task
from .models import StudentCheckResult, History
from .customfuncs import checkTask

@shared_task
def run_check_task(file_name):
    results = checkTask(file_name)
    hist = History.objects.filter(archivename=file_name).first()
    for result in results:
        StudentCheckResult.objects.update_or_create(
            name=result.get("name"),
            kr_type=result.get("kr_type"),
            file_name=result.get("file_name"),
            defaults={
                'grade': result.get("grade"),
                'comment': result.get("comment")
            }
        )
    hist.check_date = timezone.now().strftime("%d-%m-%Y %H:%M:%S")
    hist.save()
