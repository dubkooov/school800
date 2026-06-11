"""
URL configuration for schoolproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from school import views

urlpatterns = [
    path('', views.promo, name="promo"),
    path('home/', views.home, name="home"),
    path('list_tasks/<str:file_name>/', views.list_tasks, name="list_tasks"),
    path('task/<int:kr_type>/<str:file_name>/', views.task, name="task"),
    path('history/clear/', views.clear_history, name='clear_history'),
    # path('success/', views.upload_success, name="success"),
    path('admin/', admin.site.urls),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
