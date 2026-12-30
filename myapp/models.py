from django.db import models
from django.utils import timezone

# Create your models here.



class Product(models.Model):


    name = models.CharField(max_length=200, unique=True)

    brand = models.CharField(max_length=100, blank=True, null=True)

    category = models.CharField(max_length=100, blank=True, null=True)

    image = models.ImageField(upload_to='products/', blank=True, null=True)

    location = models.CharField(max_length=100, blank=True, null=True)

    expiry = models.DateField(blank=True, null=True)

    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    sale_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    low_stock_limit = models.PositiveBigIntegerField(default=3)

    gender = models.CharField(max_length=50, blank=True, null=True)

    description = models.TextField(blank=True, null=True)

    barcode = models.CharField(max_length=100, unique=True, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return self.name


    @property
    def stock_status(self):
        if self.quantity <= 0:
            return "Out of Stock"
        
        elif self.quantity <= self.low_stock_limit:
            return "Low Stock"

        else:
            return "In Stock"


    @property
    def expiry_status(self):
        if not self.expiry:
            return "NO Expiry"

        today = timezone.localdate()
        days_left = (self.expiry - today).days
        if days_left < 0:
            return "Expired"

        elif days_left <= 60:
            return "Expired Soon"

        else:
            return "Valid"


class Supplier(models.Model):
    name = models.CharField(max_length=200, unique=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    address = models.TextField()
    opening_due =models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return self.name

    
class SupplierPayment(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    previous_due = models.DecimalField(max_digits=12, decimal_places=2)
    date_time = models.DateTimeField(auto_now_add=True)
    note = models.CharField(max_length=500, blank=True, null=True)

    def __str__(self):
        return f'{self.supplier.name}-{self.amount}'


class Purchase(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='purchase', null=True)
    invoice_number = models.CharField(max_length=100, null=True, blank=True, unique=True)
    purchase_date = models.DateField(default=timezone.localdate)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    due_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True, null=True)

    
  
    def save(self, *args, **kwargs):

     if not self.invoice_number:
            last_purchase = Purchase.objects.order_by('-id').first()
            if last_purchase:
                number = last_purchase.id + 1
            else:
                number = 1
            self.invoice_number = f'PUR-{number:05d}'
     self.due_amount = self.total_amount - self.paid_amount
     super().save(*args, **kwargs)

    
    def __str__(self):
        return self.supplier.name if self.supplier else  "No Supplier"

    
class PurchaseItems(models.Model):
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('Product', on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2)
    expiry = models.DateField(null=True, blank=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)


    def save(self, *args, **kwargs):
        self.subtotal = self.quantity * self.purchase_price
        super().save(*args, **kwargs)


    def __str__(self):
        if self.product:
          return str(self.product)
        return f'PurchaseItems {self.id}'

    
class Customer(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField(blank=True, null=True)
    opening_due =models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateField(auto_now_add=True,)
    update_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name



class CustomerPayment(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    note = models.TextField(max_length=500, null=True, blank=True)
    date_time = models.DateTimeField(auto_now_add=True)
    previous_due = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f'{self.customer.name} - {self.amount}'
    

class Sale(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name='sales')
    invoice_number = models.CharField(max_length=100, blank=True, null=True, unique=True)
    sale_date =models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    due_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return self.invoice_number


    def save(self, *args, **kwargs):
        if not self.invoice_number:
            last_sale = Sale.objects.order_by('-id').first()
            if last_sale:
                number = last_sale.id + 1
            else:
                number = 1
            self.invoice_number = f'INV-{number:04d}'

        self.due_amount = self.total_amount - self.discount - self.paid_amount
        super().save(*args, **kwargs)

   
class SaleItems(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='sale_items')
    quantity = models.PositiveIntegerField()
    sale_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return self.product.name

    def save(self, *args, **kwargs):
        self.subtotal = (self.quantity * self.sale_price) - (self.quantity * self.discount)
        super().save(*args, **kwargs)


class SaleReturn(models.Model):
    salereturn = models.ForeignKey(Sale, on_delete=models.PROTECT, related_name='returns')
    return_number = models.CharField(max_length=25, null=True, blank=True, unique=True)
    rtn_date = models.DateTimeField(auto_now_add=True)
    rtn_amount = models.DecimalField(max_digits=12, decimal_places=2)
    note = models.CharField(max_length=300, null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.return_number:
            last_return = SaleReturn.objects.order_by('-id').first()
            if last_return:
                next_number = last_return.id + 1
            else:
                next_number = 1

            self.return_number = f'RTN-{next_number: 04d}'

        super().save(*args, **kwargs)

    def __str__(self):
        return self.return_number


class SaleReturnitem(models.Model):
    salereturn = models.ForeignKey(SaleReturn, on_delete=models.PROTECT, related_name='returnitems')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='salereturnproduct')
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    product_discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    invoice_discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)


    def __str__(self):
        return f'{self.salereturn.return_number} - {self.product.name}'
    
    
    

    
