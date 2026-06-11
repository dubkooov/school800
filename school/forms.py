from django import forms
from .models import Document, History
import os

class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ('uploaded_file',)

    def clean_uploaded_file(self):
        file = self.cleaned_data.get('uploaded_file')
        ext = os.path.splitext(file.name)[1].lower()
        if ext not in ['.zip', '.rar']:
            raise forms.ValidationError('Только .zip and .rar архивы поддерживаются.')
        return file

class HistoryForm(forms.ModelForm):
    class Meta:
        model = History
        fields = ['date', 'krname', 'archivename', 'check_date', 'number_files']
