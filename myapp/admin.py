from django.contrib import admin
from .models import *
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
admin.site.register(SaleReturn),
admin.site.register(SaleReturnitem),

