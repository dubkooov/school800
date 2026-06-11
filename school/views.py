from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.utils import timezone
from .forms import DocumentForm, HistoryForm

from .models import History, StudentCheckResult

from .customfuncs import *
from .tasks import run_check_task

# Create your views here.

def promo(request):
    return render(request, "promo.html")

def home(request):
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save()
            file_name = doc.uploaded_file.name.split('/')[-1]
            file_ext = file_name.split(".")[-1].lower()
            file = "media/" + doc.uploaded_file.name
            setHistory(
                    # date = timezone.now().strftime("%d-%m-%Y %H:%M:%S"),
                    date = timezone.now(),
                    krname = file_name.split(".")[0].replace("_", " "),
                    archivename = file_name,
                    check_date = "Проверка",
                    number_files = countFilesInArchive(file, file_ext)
            )
            extractArchive(file, file_ext)
            # results = checkTask(file_name)
            # for result in results:
            #     StudentCheckResult.objects.create(
            #             name=result.get("name"),
            #             grade=result.get("grade"),
            #             comment=result.get("comment"),
            #             kr_type=result.get("kr_type"),
            #             file_name=result.get("file_name")
            #     )
            run_check_task.delay(file_name)
            return redirect('home')
    else:
        form = DocumentForm()
        hists = History.objects.all().order_by("-date")
        if hists.exists():
            for hist in hists:
                if hist.check_date:
                    hist.is_checking = hist.check_date.split(":")[0] == "Проверка"
                else:
                    hist.is_checking = False
    context = {
        'form': form,
        'hists': hists
    }
    
    if hists.exists():
        context['hist.is_checking'] = hist.is_checking
    else:
        context['hist.is_checking'] = None

    return render(request, 'homepage.html', context)

def task(request, kr_type, file_name):
    results = StudentCheckResult.objects.filter(kr_type=kr_type, file_name=file_name)
    kr_type = file_name.split(".")[0].replace("_", " ")
    return render(request, 'task.html', {'students': results, 'file_name': file_name, 'kr_type': kr_type})


def list_tasks(request, file_name):
    filename = StudentCheckResult.objects.filter(file_name=file_name)
    kr_types = filename.values_list('kr_type', flat=True).distinct()
    kr_type = file_name.split(".")[0].replace("_", " ")
    return render(request, "list_tasks.html", {'kr_types': kr_types, 'file_name': file_name, 'kr_type': kr_type})


def clear_history(request):
    History.objects.all().delete()
    StudentCheckResult.objects.all().delete()
    return redirect('home')
