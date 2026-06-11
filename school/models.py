from django.db import models
from .storage import OverwriteStorage

# Create your models here.

class Document(models.Model):
    uploaded_file = models.FileField(storage=OverwriteStorage(), upload_to='uploads/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

class History(models.Model):
    # date = models.CharField(max_length=255)
    date = models.DateTimeField()
    krname = models.CharField(max_length=255)
    archivename = models.CharField(max_length=255)
    check_date = models.CharField(max_length=255)
    number_files = models.CharField(max_length=255)

class StudentCheckResult(models.Model):
    name = models.CharField(max_length=255)
    grade = models.CharField(max_length=10)
    comment = models.TextField(default="No comment")
    kr_type = models.IntegerField()
    file_name = models.CharField(max_length=255, default="No comment")

    class Meta:
        unique_together = ('name', 'kr_type', 'file_name')
