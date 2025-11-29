from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Our tasks API
    path('api/tasks/', include('tasks.urls')),
]
