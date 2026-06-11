from .models import History
from contextlib import closing
from zipfile import ZipFile
from rarfile import RarFile
from pdf2image import convert_from_path
import os
import shutil
import gc
from random import choice
import re
from .gptshki import prompts_OCR, ocrTask, evaluateTask, checkKR, api_keys

def setHistory(date, krname, archivename, check_date, number_files):
    History.objects.update_or_create(
        archivename=archivename,
        defaults={
            'date': date,
            'krname': krname,
            'check_date': check_date,
            'number_files': number_files
        }
    )

def countFilesInArchive(file, ext):
    count = "Неизвестно"
    if ext == "zip":
        with closing(ZipFile(file)) as archive:
            count = len(archive.infolist())
    elif ext == "rar":
        with closing(RarFile(file)) as archive:
            count = len(archive.infolist())

    return count

def is_likely_cp866(encoded_name):
    try:
        raw_bytes = encoded_name.encode('cp437', errors='replace')
        decoded = raw_bytes.decode('cp866', errors='replace')
        cyrillic_chars = re.findall(r'[\u0400-\u04FF]', decoded)
        if len(cyrillic_chars) > 0 and len(cyrillic_chars) / len(decoded) > 0.3:
            return decoded
    except Exception:
        pass
    return None

def extractArchive(file, ext):
    file_name = file.split('/')[-1]
    if os.path.exists(f'media/extracted/{file_name}'):
        shutil.rmtree(f'media/extracted/{file_name}')

    if ext == "zip":
        archive_class = ZipFile
    elif ext == "rar":
        archive_class = RarFile

    with closing(archive_class(file)) as archive:
        for info in archive.infolist():
            name = info.filename
            decoded_name = is_likely_cp866(name) or name
            output_path = os.path.join(f'media/extracted/{file_name}/pdf', decoded_name)

            if info.is_dir() if ext == "zip" else info.isdir():
                os.makedirs(output_path, exist_ok=True)
                continue

            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with archive.open(info) as source, open(output_path, "wb") as target:
                target.write(source.read())

def get_tasks(path, kr_type):
    # Координаты, по которым вырезаются задания
    # КР -> Страница -> Задание -> Координаты
    # Нумерация страниц с 0, где нулевая страница - титульник
    crops = {
        1: {1: {'multiply': (0,    0, 1240,  590),
                'division': (0,  550, 1240, 1100),
                'table': (0, 1080, 1240, 1690)},
            2: {'summa': (0,    0,  1240,  360)}},
        2: {2: {'equation': (0,    0,  1240,  890)}}
    }
    '''
    Вырезает задачи из pdf файла
    
    path - путь к pdf файлу работы
    kr_type - номер КР

    Вывод:
    cropped - список пар (i, task), где i - номер задания, task - jpg файл задания
    '''
    pages = convert_from_path(path, dpi=150)
    cropped = []
    try:
        for p in range(len(pages)):
            page = pages[p]
            if (p not in crops[kr_type]):
                page.close()
                continue

            for i, coords in crops[kr_type][p].items():
                cropped.append((i, page.crop(coords)))
            page.close()
    except Exception as e:
        print(f"\nget_tasks: Error on {path}: {e}")

    finally:
        del pages
        gc.collect()

    return cropped

def checkTask(file_name):
    dirpath = f"media/extracted/{file_name}/pdf/"
    imagepath = f"media/extracted/{file_name}/images/"
    os.mkdir(imagepath)
    # os.system(f"convmv -f cp866 -t utf-8 {dirpath}*.pdf --notest --nosmart")
    pdfs = os.listdir(dirpath)
    checked_persons = []
    hist = History.objects.filter(archivename=file_name).first()
    for it, pdf in enumerate(pdfs, start=1):
        progress = f'Проверка: {int(it / len(pdfs) * 100)}%'
        hist.check_date = progress
        hist.save()
        kr_type = int(pdf.split(" ")[1])
        path = dirpath + pdf
        tasks = get_tasks(path, kr_type)
        evaluated_tasks = ""
        for task_type, task in tasks:
            img = f"{imagepath}{pdf}-{task_type}.jpg"
            task.save(img, "JPEG")

            try:
                while True:
                    try:
                        recognized_task = ocrTask(img, prompts_OCR[task_type], choice(api_keys))
                    except Exception as e:
                        print(f'\nocrTask: {e}')
                        continue
                    break
                while True:
                    try:
                        evaluated_task = evaluateTask(recognized_task, choice(api_keys))
                    except Exception as e:
                        print(f'\nevaluateTask: {e}')
                        continue
                    break
                evaluated_tasks += f'{evaluated_task}\n'
            finally:
                if os.path.exists(img):
                    os.remove(img)
                task.close()
                del task

        while True:
            try:
                raw_result = checkKR(evaluated_tasks, choice(api_keys))
                # check_raw_result = checkRawResult(raw_result)
                # print(f"check_raw_result = {check_raw_result}")
                # if 'dubkooooooooooooov' in check_raw_result:
                    # continue
                grade = raw_result[-1]
                comment = raw_result[:-1].replace("*", "").replace("#", "").replace("$", "").replace("\\cdot", "* ")
                name = pdf.rsplit(".", 1)[0].split(f' {str(kr_type)} ')[1]
                checked_persons.append({
                    "name": name,
                    "grade": grade,
                    "comment": comment,
                    "kr_type": kr_type,
                    "file_name": file_name
                })
            except Exception as e:
                print(f'\ncheckKR: {e}')
                continue
            break

        gc.collect()

    return checked_persons
