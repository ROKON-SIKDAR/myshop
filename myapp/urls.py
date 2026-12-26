from django.urls import path
from .import views

urlpatterns = [
    path('', views.index, name='index'),
    path('add_product/', views.add_product, name='add_product'),
    path('product_list/', views.product_list, name='product_list'),
    
    path('edit/<int:id>/', views.edit, name='edit'),
    path('delete/<int:id>/', views.delete, name='delete'),

    path('purchaseitems/', views.purchaseitems, name='purchaseitems'),
    path('supplier/', views.supplier, name='supplier'),

    path('purchase_history/', views.purchase_history, name='purchase_history'),
    path('purchase-details/<int:id>/', views.purchasedetails, name='purchasedetails'),
    path('purchase_delete/<int:id>/', views.purchase_delete, name='purchase_delete'),
    
    path('product_status/', views.product_status, name='product_status'),

    path('new_sale/', views.new_sale, name='new_sale'),
    path('sale_list/', views.sale_list, name='sale_list'),

    path('sale-details/<int:id>/', views.sale_details, name='sale_details'),

    path('customer/', views.customer, name='customer'),
    path('customer_list/', views.customer_list, name='customer_list'),
    path('customer_edit/<int:id>/', views.customer_edit, name='customer_edit'),
    path('customer_delete/<int:id>/', views.customer_delete, name='customer_delete'),
    path('customer-details/<int:id>/', views.customer_details, name='customer_details'),
    path('customerpayment/<int:id>/', views.customerpayment, name='customerpayment'),
    path('customer_recipts/<int:id>/', views.customer_recipts, name='customer_recipts'),

    path('supplierpayment/<int:id>/', views.supplierpayment, name='supplierpayment'),
    path('supplier_receipt/<int:id>/', views.supplier_recipts, name='supplier_recipts'),
    path('supplier_list/', views.supplier_list, name='supplier_list'),
    path('supplier_delete/<int:id>/', views.supplier_delete, name='supplier_delete'),
    path('supplier_edit/<int:id>/', views.supplier_edit, name='supplier_edit'),

    path('salereturn/<int:id>/', views.salereturn, name='salereturn'),
    path('salereturn-view/', views.salereturn_view, name='salereturn_view'),
    
]
