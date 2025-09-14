from django.urls import path 
from .views import DemandCreateView , InboxListView , DemandUpdateStatusView

urlpatterns = [
    path('demands/create/', DemandCreateView.as_view(), name='demand-create'),
    path('demands/inbox/', InboxListView.as_view(), name='demand-inbox'),
    path('demands/update-status/', DemandUpdateStatusView.as_view(), name='demand-update-status'),
]

