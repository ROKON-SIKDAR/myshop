from django.contrib import admin
from .models import ( 
Product, 
Supplier, 
PurchaseItems, 
Purchase, Customer, 
Sale, SaleItems, 
CustomerPayment, 
SupplierPayment,
)
# Register your models here.
admin.site.register (Product),
admin.site.register(PurchaseItems),
admin.site.register(Purchase),
admin.site.register(Supplier),
admin.site.register(Customer),
admin.site.register(Sale),
admin.site.register(SaleItems),
admin.site.register(CustomerPayment),
admin.site.register(SupplierPayment),

