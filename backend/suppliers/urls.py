from django.urls import path

from suppliers.views import (
    SupplierCreateAPIView,
    SupplierListAPIView,
    SupplierDetailAPIView,
    SupplierProfileAPIView, # Naya view
    PaymentMaterialDetailsListAPIView,
    PaymentMaterialDetailsCreateAPIView,
    PaymentMaterialDetailsRetrieveUpdateDestroyAPIView,
    # Combined/Nested Transactions views
    PaymentTransactionNestedListCreateAPIView,
    PaymentTransactionNestedRetrieveUpdateDestroyAPIView
)

urlpatterns = [
    # Supplier API Endpoints (Admin Only)
    #post , create new user and profile(tested)
    path('suppliers/create/', SupplierCreateAPIView.as_view(), name='supplier-create'),
    #get , only admin can see all suppliers list(tested)
    path('suppliers/', SupplierListAPIView.as_view(), name='supplier-list'),
    #enter into specific, supplier(tested)
    path('suppliers/<int:pk>/', SupplierDetailAPIView.as_view(), name='supplier-detail'),
    
    #supplier
    #supplier to see to see their profile
    path('my-profile/', SupplierProfileAPIView.as_view(), name='supplier-profile'),

    #admin , and supllier both can see list of payments, by get method
    path('payments/', PaymentMaterialDetailsListAPIView.as_view(), name='payment-list'),
    #only admin can create new payment record
    path('payments/create/', PaymentMaterialDetailsCreateAPIView.as_view(), name='payment-create'),
    #admin and supplier both can acess , specfic list
    #admin can update , delete , retrive the list
    #supplier will only retrieve
    path('payments/<int:pk>/', PaymentMaterialDetailsRetrieveUpdateDestroyAPIView.as_view(), name='payment-detail'),


 # PaymentTransaction
 #create new transctions by admin , 
    path('payments/<int:payment_pk>/transactions/', PaymentTransactionNestedListCreateAPIView.as_view(), name='payment-transactions-list-create'),
    path('payments/<int:payment_pk>/transactions/<int:pk>/', PaymentTransactionNestedRetrieveUpdateDestroyAPIView.as_view(), name='payment-transactions-detail'),
]