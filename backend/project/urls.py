from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from app.views import (
    CustomJWTLoginView,
    ProtectedProfileView,
    AdminCreateEmployeeView,
    AdminUpdateEmployeeView,
    EmployeeDocumentListCreateView,
    AdminUpdateDeleteDocumentView
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/login/', CustomJWTLoginView.as_view(), name='custom_jwt_login'),
    path('api/profile/', ProtectedProfileView.as_view()),

    # ✅ Admin Routes
    path('api/create-employee/', AdminCreateEmployeeView.as_view(), name='create_employee'),
    path('api/update-employee/<int:pk>/', AdminUpdateEmployeeView.as_view(), name='update_employee'),
    
    # documents
    # create and get
    path('api/profiles/<int:profile_id>/documents/', EmployeeDocumentListCreateView.as_view(), name='employee-docs'),
    # update and delete
    path('api/documents/<int:doc_id>/', AdminUpdateDeleteDocumentView.as_view(), name='update-delete-doc'),

    # JWT Token Endpoints
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)