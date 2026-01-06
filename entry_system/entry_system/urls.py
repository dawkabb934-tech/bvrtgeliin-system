from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

# / → login руу чиглүүлэх
def root_redirect(request):
    return redirect('login')

urlpatterns = [
    path('', root_redirect, name='root'),   # Хамгийн чухал!

    # Django-н стандарт login/logout
    path('accounts/', include('django.contrib.auth.urls')),

    # Visitors апп
    path('visitors/', include('visitors.urls')),

    # Officer movement нь visitors.urls дотроо байгаа
    # Тиймээс энд давхар оруулах шаардлагагүй

    # Admin
    path('admin/', admin.site.urls),
]
