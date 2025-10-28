from django.contrib import admin
from django.urls import path , include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/' , include('login.urls')),
    path('api/' , include('profilepage.urls')),
    path('api/', include('payment.urls')),
    path('api/' , include('attendance.urls')),
    path('api/', include('attendance.urls')),
    path('api/' , include('suppliers.urls')),
    path('api/', include('projectsss.urls')),
    path('api/' , include('demands.urls')),
    path('api/' , include('loan.urls')),
] 
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

#+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
