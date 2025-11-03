from django.contrib import admin
from django.urls import path, include
from examapp import views   # ← これを追加！

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('examapp.urls')),
    path('logout/', views.user_logout, name='logout'),  # ← これでOK
]