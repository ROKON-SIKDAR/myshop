from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Q
from rapidfuzz import fuzz
from django.db import transaction
from decimal import Decimal, InvalidOperation 
from django.utils import timezone
from datetime import timedelta
from django.utils.dateparse import parse_date
from datetime import datetime
from datetime import date
from .models import *

# Create your views here.


def index(reqest):
    products = Product.objects.all().order_by('name')
    count = Product.objects.count()
    count_purches = Purchase.objects.count()
    today = timezone.now().date()
    six_months = today + timedelta(days=60)

    out_of_stock = 0
    low_stock = 0
    expiry_products = 0
    expire_soon = 0

    for product in products:
        if product.quantity == 0:
            out_of_stock += 1


        elif product.quantity <= product.low_stock_limit:
            low_stock += 1

        if product.expiry and product.expiry < today:
            expiry_products += 1

        elif product.expiry and today <= product.expiry <= six_months:
            expire_soon += 1

        
    context = {
        'count': count,
        'product': products,
        'count_purches': count_purches,
        'out_of_stock': out_of_stock,
        'low_stock': low_stock,
        'expiry_products': expiry_products,
        'expire_soon': expire_soon,
    }

    return render(reqest, 'index.html', context)

@transaction.atomic
def add_product(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if name and Product.objects.filter(name=name).exists():
           messages.error(request, 'This name  already exists! Please use another Product name.')
           return redirect('add_product')
        
        brand = request.POST.get('brand')
        category = request.POST.get('category')
        image = request.FILES.get('image')
        location = request.POST.get('location')
        expiry = request.POST.get('expiry') or None
        purchase_price = request.POST.get('purchase_price') or 0
        sale_price = request.POST.get('sale_price') or 0
        discount = request.POST.get('discount') or 0
        quantity = request.POST.get('quantity') or 0
        low_stock_limit = request.POST.get('low_stock_limit') or 3
        gender = request.POST.get('gender')
        description = request.POST.get('description')
        barcode = request.POST.get('barcode') or None
        if barcode and Product.objects.filter(barcode=barcode).exists():
          messages.error(request, 'This barcode already exists! Please use another barcode.')
          return redirect('add_product')

        Product.objects.create(
            name=name, brand=brand, category=category, image=image, 
            location=location, expiry=expiry, purchase_price=purchase_price, 
            sale_price=sale_price, discount=discount, quantity=quantity, 
            low_stock_limit=low_stock_limit, gender=gender, description=description, barcode=barcode
        )

        messages.success(request, 'Product added successfully!')
        return redirect('add_product')

    return render(request, 'add_product.html')

@transaction.atomic
def product_list(request):

    search = request.GET.get('search', '').strip()

    all_products = Product.objects.all().order_by('-id')

    if search:

        products = []

        for product in all_products:

            name_score = fuzz.WRatio(
                search.lower(),
                product.name.lower()
            )

            brand_score = fuzz.WRatio(
                search.lower(),
                (product.brand or '').lower()
            )

            barcode_score = fuzz.WRatio(
                search.lower(),
                (product.barcode or '').lower()
            )

            if name_score >= 60 or brand_score >= 60 or barcode_score >= 100:
             products.append(product)

    else:
        products = all_products

    paginator = Paginator(products, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'search': search,
    }

    return render(request, 'product_list.html', context)

@transaction.atomic
def product_status(request):
    products = Product.objects.all()

    out_of_stock = []
    low_stock = []
    expired = []
    expired_soon = []

    for product in products:
        if product.quantity <= 0:
            out_of_stock.append(product)

        elif product.quantity <= product.low_stock_limit:
            low_stock.append(product)

        if product.expiry_status == 'Expired':
            expired.append(product)

        elif product.expiry_status == 'Expired Soon':
            expired_soon.append(product)


    all_products = []
    seen = set()

    for product in (
        out_of_stock
        + low_stock
        + expired
        + expired_soon
    ):

        if product.id not in seen:
            all_products.append(product)
            seen.add(product.id)

    contains = {
                'products': all_products,
                'out_of_stock': out_of_stock,
                'low_stock': low_stock,
                'expired': expired,
                'expired_soon': expired_soon,
                }


    return render(request, 'product_status.html', contains)

@transaction.atomic
def edit(request, id):

    product = Product.objects.get(id=id)

    if request.method == 'POST':

        name = request.POST.get('name')

        if Product.objects.filter(name=name).exclude(id=id).exists():
            messages.error(request, 'Product name already exists!')
            return redirect('edit', id=id)

        brand = request.POST.get('brand')
        category = request.POST.get('category')
        image = request.FILES.get('image')
        location = request.POST.get('location')
        expiry = request.POST.get('expiry')
        purchase_price = request.POST.get('purchase_price') or 0
        sale_price = request.POST.get('sale_price') or 0
        discount = request.POST.get('discount') or 0
        quantity = request.POST.get('quantity') or 0
        low_stock_limit = request.POST.get('low_stock_limit') or 3
        gender = request.POST.get('gender')
        description = request.POST.get('description')
        barcode = request.POST.get('barcode')

        if barcode and Product.objects.filter(barcode=barcode).exclude(id=id).exists():
            messages.error(request, 'This barcode already exists!')
            return redirect('edit', id=id)

        product.name = name
        product.brand = brand
        product.category = category

        if image:
            product.image = image

        product.location = location
        product.expiry = expiry
        product.purchase_price = purchase_price
        product.sale_price = sale_price
        product.discount = discount
        product.quantity = quantity
        product.low_stock_limit = low_stock_limit
        product.gender = gender
        product.description = description
        product.barcode = barcode

        product.save()

        messages.success(request, 'Product updated successfully!')
        return redirect('product_list')

    return render(request, 'edit.html', {'product': product})

def delete(request, id):

    product = Product.objects.get(id=id)

    if request.method == "POST":

        product.delete()

        messages.success(request, 'Product Deleted Successfully!')

        return redirect('product_list')

    return render(request, 'delete.html', {'product': product})

@transaction.atomic
def supplier_list(request):
    search = request.GET.get('search', '')

    count = Supplier.objects.count()

    supplier_obj = Supplier.objects.all().order_by('name')
    if search:
            supplier_obj = Supplier.objects.filter(
                Q(name__icontains=search)
            )

    context = {
        'count': count,
        'supplier_obj': supplier_obj,
        'search': search,
    }
    return render(request, 'supplier_list.html', context)

@transaction.atomic
def supplier(request):
    search = request.GET.get('search', '')
    supplier = Supplier.objects.all().order_by('name')
    counts = Supplier.objects.count()
    if search:
        supplier = Supplier.objects.filter(
            Q(name__icontains=search)
        )


    if request.method == 'POST':
        name = request.POST.get('supplier_name').strip()
        phone = request.POST.get('supplier_phone', '').strip()
        address = request.POST.get('address', '').strip()

        if name:

          if not Supplier.objects.filter(name__iexact=name).exists():
            Supplier.objects.create(name=name, phone=phone,address=address)
            messages.success(request, 'Supplier added Successfully!')
            return redirect('supplier')
          else:
            messages.error(request, 'Supplier already exists!')
        else:
            messages.error(request, 'Supplier name is required!')
    return render(request, 'supplier.html', {'supplier': supplier, 'search': search, 'counts': counts})

@transaction.atomic
def supplierpayment(request, id):
    try:

        Supplier_obj = Supplier.objects.get(id=id)
        supplierpayment = SupplierPayment.objects.filter(supplier=Supplier_obj).order_by('-id')

        
        if request.method == 'POST':
            with transaction.atomic():
                amount = Decimal(request.POST.get('amount') or '0')
                if amount <= 0:
                   messages.error(request, 'Invalid Amount')
                   return redirect('supplierpayment', id=id)
                note = request.POST.get('note')

                if Supplier_obj.opening_due < amount:
                    messages.error(request, 'Payment More Than opening_Due')
                    return redirect('supplierpayment', id=id)

                previous_due = Supplier_obj.opening_due

                Supplier_obj.opening_due -= amount
                Supplier_obj.save()

                SupplierPayment.objects.create(supplier=Supplier_obj, previous_due=previous_due, amount=amount, note=note)
                messages.success(request, 'Payment Successful')
                return redirect('supplierpayment', id=id)

    except Supplier.DoesNotExist:
        messages.error(request, 'Supplier not found')
        return redirect('supplier')
    return render(request, 'supplierpayment.html', {'Supplier': Supplier_obj, 'supplierpayment': supplierpayment})

@transaction.atomic
def supplier_recipts(request, id):
    supplierpayment = SupplierPayment.objects.get(id=id)

    previous_due = supplierpayment.previous_due
    amount = supplierpayment.amount
    current_due = previous_due - amount

    context = {
        'previous_due': previous_due,
        'amount': amount,
        'current_due': current_due,
        'supplierpayment': supplierpayment
    }

    return render(request, 'supplier_recipts.html', context)

@transaction.atomic
def supplier_delete(request, id):
    supplier = Supplier.objects.get(id=id)
    supplier.delete()
    return redirect('supplier_list')

@transaction.atomic
def supplier_edit(request, id):
    supplier = Supplier.objects.get(id=id)
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                supplier.name = request.POST.get('supplier_name', '').strip()
                supplier.phone = request.POST.get('supplier_phone', '').strip()
                supplier.address = request.POST.get('address', '').strip()
                supplier.save()
                messages.success(request, 'Supplier name Update success!')
                return redirect('supplier_list')


        except Exception as e:
            messages.error(request, 'Something went wrong. Try again!')
            return redirect('supplier_edit', id=id)
        
    return render(request, 'supplier_edit.html', {'supplier': supplier})

@transaction.atomic
def purchaseitems(request):
    supplier_search = request.GET.get('supplier_search', '')
    product_search = request.GET.get('product_search', '')

    purchaseItems = PurchaseItems.objects.all()
    purchase = Purchase.objects.all()

    product = Product.objects.all()
    supplier = Supplier.objects.all()

    if supplier_search:
        supplier = Supplier.objects.filter(
            Q(name__icontains=supplier_search)
            )

    if product_search:
        product = Product.objects.filter(
        Q(name__icontains=product_search)
    )
    

    if request.method == "POST":
        with transaction.atomic():
        
         supplier_id = request.POST.get('supplier')
         if not supplier_id:
            messages.error(request, 'Supplier is required')
            return redirect('purchaseitems')

         invoice_number = request.POST.get('invoice_number')
         if not invoice_number:
            messages.error(request, 'Invoice number is required')
            return redirect('purchaseitems')

         check_invoice_number = Purchase.objects.filter(invoice_number=invoice_number).exists()
         if check_invoice_number:
            messages.error(request, 'This Invoice Number Already Exists!')
            return redirect('purchaseitems')

         purchase_date = request.POST.get('purchase_date') or timezone.localdate()

         product_list = request.POST.getlist('product')
         quantity_list = request.POST.getlist('quantity')
         purchase_price_list = request.POST.getlist('purchase_price')
         expiry_date = request.POST.getlist('expiry')

         total_amount = Decimal(request.POST.get('total_amount') or 0)
         paid_amount = Decimal(request.POST.get('paid_amount') or 0)

         note = request.POST.get('note')

         due_amount = total_amount - paid_amount

         purchase = Purchase.objects.create(supplier_id=supplier_id, 
                                invoice_number=invoice_number, 
                                purchase_date=purchase_date, 
                                total_amount=total_amount, 
                                paid_amount=paid_amount, 
                                due_amount=due_amount,
                                note=note)

         subtotal = 0 

         for product_id, quantity, purchase_price, expiry in zip(product_list, quantity_list, purchase_price_list, expiry_date):

           quantity = int(quantity)
           purchase_price = Decimal(purchase_price or 0)
           subtotal = quantity * purchase_price


           PurchaseItems.objects.create(purchase=purchase, 
                                                     product_id=product_id,
                                                     quantity=quantity,
                                                     purchase_price=purchase_price,
                                                     expiry=expiry, 
                                                     subtotal=subtotal)


           product_obj = Product.objects.get(id=product_id)
           product_obj.quantity += quantity
           product_obj.save()
           if not PurchaseItems:
               messages.error(request, 'Not Product Selete')
               return redirect('purchaseitems')

         supplier_obj = Supplier.objects.get(id=supplier_id)
         supplier_obj.opening_due += due_amount
         supplier_obj.save()


    context = {
        'product': product,
        'supplier': supplier,
        'purchaseItems': purchaseItems,
        'purchase': purchase,
        'product_search': product_search,
        'supplier_search': supplier_search,
    }

    return render(request, 'purchaseitems.html', context)

@transaction.atomic
def purchase_history(request):
    search = request.GET.get('search', '')
    purchase = Purchase.objects.all().order_by('-id')

    if search:
        purchase = purchase.filter(
            Q(supplier__name__icontains=search)|
            Q(invoice_number__icontains=search)
        )

    context = {
        'search': search,
        'purchase': purchase,
        'purchase': purchase,
        }
    return render(request, 'purchase_history.html', context)

@transaction.atomic
def purchasedetails(request, id):

    purchase = Purchase.objects.get(id=id)

    purchase_items = PurchaseItems.objects.filter(
        purchase=purchase
    )

    context = {
        'purchase': purchase,
        'purchase_items': purchase_items,
    }

    return render(
        request, 'purchase_details.html', context)

@transaction.atomic
def purchase_delete(request, id):

    purchase = Purchase.objects.get(id=id)

    purchase.delete()

    return redirect('purchase_history')

@transaction.atomic
def new_sale(request):
    search = request.GET.get('search', '').strip()
    customer = Customer.objects.all()
    products = Product.objects.all()

    all_product = []
    if search:

        for product in products:

            name_score = fuzz.WRatio(
                search.lower(),
                product.name.lower()
            )

            brand_score = fuzz.WRatio(
                search.lower(),
                (product.brand or '').lower()
            )

            barcode_score = fuzz.WRatio(
                search.lower(),
                str(product.barcode or '')
            )

            if (
                name_score >= 60 or
                brand_score >= 60 or
                barcode_score >= 100
            ):
                all_product.append(product)

        products = all_product

            
    try:
        with transaction.atomic():
            if request.method == 'POST':
                customer_id = request.POST.get('customer')
                customer_obj = None
                if customer_id:
                    customer_obj = Customer.objects.get(id=customer_id)
                
                discount = Decimal(request.POST.get('discount') or '0.0')
                paid_amount = Decimal(request.POST.get('paid_amount') or '0.0')

                product_list = request.POST.getlist('product')
                if not product_list:
                    raise ValueError('Please select a product')
                
                quantity_list = request.POST.getlist('quantity')
                sale_price_list = request.POST.getlist('sale_price')
                discount_list = request.POST.getlist('discount_list')



                total_amount = Decimal('0.0')

                sale_obj = Sale.objects.create(customer=customer_obj, discount=discount, paid_amount=paid_amount)



                for product_id, quantity, sale_price, discount_item in zip(
                                                                          product_list,
                                                                          quantity_list,
                                                                          sale_price_list,
                                                                          discount_list):

                    product_obj = Product.objects.get(id=product_id)
                    

                    quantity = int(quantity)

                    sale_price = Decimal(sale_price)
                    discount_item = Decimal(discount_item or '0.0')

                    if quantity <= 0:
                      raise ValueError('Invalid quantity')

                    subtotal = quantity * sale_price
                    subtotal -= discount_item * quantity
                    total_amount += subtotal




                    if product_obj.quantity < quantity:
                       raise ValueError(f'invalid quantity {product_obj.name} ')



                    saleItems = SaleItems.objects.create(sale=sale_obj, 
                                                         product=product_obj, 
                                                         quantity=quantity, 
                                                         discount=discount_item, 
                                                         sale_price=sale_price)



                    product_obj.quantity -= quantity
                    product_obj.save()
            

                total_amount -= discount
                
                if paid_amount < 0 or paid_amount > total_amount:
                    raise ValueError('invalide amount check')
                due = total_amount - paid_amount

                if not customer_obj and paid_amount != total_amount:
                   raise ValueError('Without customer, full payment is required')


                sale_obj.total_amount = total_amount
                sale_obj.save()


                if customer_obj:
                    customer_obj.opening_due += due
                    customer_obj.save()


                return redirect('sale_details', id=sale_obj.id)



                    
    except Exception as e:
           messages.error(request, str(e))

           return redirect('new_sale')


    
    return render(request, 'new_sale.html', {
    'customer_obj': customer,
    'products': products,
    'search': search
})

@transaction.atomic
def sale_details(request, id):
    sale_obj = Sale.objects.get(id=id)
    sale_items = SaleItems.objects.filter(sale=sale_obj).select_related('product')
    
    return render(request, 'sale_details.html', {'sale_obj': sale_obj, 'sale_items': sale_items})

@transaction.atomic
def sale_list(request):

    sale_list = Sale.objects.all().order_by('-id')

    search_date = request.GET.get('date', '').strip()
    search_INV = request.GET.get('INV', '').strip()

    if search_date or search_INV:

        filters = Q()

        if search_date:
            try:
                datetime.strptime(search_date, '%Y-%m-%d')

                filters |= Q(sale_date__date=search_date)

            except ValueError:
                messages.error(
                    request,
                    'Invalid date! Please select a valid date.'
                )

        if search_INV:
            filters |= Q(invoice_number__icontains=search_INV)

        if filters:
            sale_list = sale_list.filter(filters)

    return render(request, 'sale_list.html', {
        'sale_list': sale_list,
        'search_date': search_date,
        'search_INV': search_INV,
    })

@transaction.atomic
def customer(request):
    customers = Customer.objects.all().order_by('name')
    try:
        with transaction.atomic():
            if request.method == 'POST':
                name = request.POST.get('name')
                phone = request.POST.get('phone')
                address = request.POST.get('address')

                customer = Customer.objects.create(name=name, phone=phone, address=address)
                messages.success(request, 'Customer Added success!')

    except Exception as e:
            messages.error(request, f'Customer add failed: {e}')

            return redirect('customer')

    return render(request, 'customer.html', {'customers': customers,})

@transaction.atomic
def customer_list(request):

    search = request.GET.get('search', '').strip()
    customers = Customer.objects.all().order_by('name')
    if search:

        all_customers = Customer.objects.all()

        customers = []

        for data in all_customers:

            name_score = fuzz.WRatio(search, data.name or '')

            address_score = fuzz.WRatio(search, data.address or '')

            if name_score >= 60 or address_score >= 60:
                customers.append(data)

        customers.sort(key=lambda x: x.name.lower())
        

    return render(request, 'customer_list.html', {'customers': customers, 'search': search
})

@transaction.atomic
def customer_edit(request, id):
    data = Customer.objects.get(id=id)
    if request.method == 'POST':
            name = request.POST.get('name')
            phone = request.POST.get('phone')
            address = request.POST.get('address')

            data.name = request.POST.get('name').strip()
            data.phone = request.POST.get('phone').strip()
            data.address = request.POST.get('address').strip()

            data.save()
            messages.success(request, 'Customer Update success!')
            return redirect('customer')

    return render(request, 'customer_edit.html', {'data': data})

@transaction.atomic
def customer_delete(request, id):
    deta = Customer.objects.get(id=id)
    deta.delete()
    return redirect('customer')

@transaction.atomic
def customer_details(request, id):
    customer = Customer.objects.get(id=id)
    invoice = Sale.objects.filter(customer=customer).order_by('-id')
    total_invoice = invoice.count()


    context = {
        'customer': customer,
        'invoice': invoice,
        'total_invoice': total_invoice,
    }
    return render(request, 'customer_details.html', context)

@transaction.atomic
def customerpayment(request, id):
    customerobj = Customer.objects.get(id=id)
    if request.method == 'POST':

        amount = Decimal(request.POST.get('amount') or '0')
        note = request.POST.get('note')

        if amount <= 0:
            messages.error(request, 'Invalid Amount')
            return redirect('customerpayment', id=id)

        if customerobj.opening_due < amount:
            messages.error(request, 'Payment more than Due')
            return redirect('customerpayment', id=id)

        previous_due = customerobj.opening_due

        with transaction.atomic():
            CustomerPayment.objects.create(customer=customerobj, amount=amount, note=note, previous_due=previous_due)

            customerobj.opening_due -= amount 
            customerobj.save()
            messages.success(request, 'Prament Success!')
            return redirect('customerpayment', id=id)

    payment = CustomerPayment.objects.filter(customer=customerobj).order_by('-id')
    payment_obj = None

    payment_id = request.GET.get('payment_id')

    if payment_id:
        payment_obj = CustomerPayment.objects.filter(
            id=payment_id,
            customer=customerobj
        ).first()


    return render(request, 'customerpayment.html', {'customer': customerobj, 'payment': payment, 'payment_obj': payment_obj})

@transaction.atomic
def customer_recipts(request, id):

    try:
        payment = CustomerPayment.objects.get(id=id)

    except CustomerPayment.DoesNotExist:
        messages.error(request, 'Payment Receipt Not Found')
        return redirect('customer_list')

    previous_due = payment.previous_due
    paid_amount = payment.amount
    current_due = previous_due - paid_amount

    return render(request, 'customer_recipts.html', {
        'payment': payment,
        'previous_due': previous_due,
        'paid_amount': paid_amount,
        'current_due': current_due,
    })



@transaction.atomic
def salereturn(request, id):

    # Step 1: Sale Invoice খুঁজে বের করা
    try:
        sale_obj = Sale.objects.get(id=id)

    except Sale.DoesNotExist:
        messages.error(request, 'Sale Not Found')
        return redirect('sale_list')

    # Step 2: POST Request
    if request.method == 'POST':

        product_list = request.POST.getlist('product')
        quantity_list = request.POST.getlist('quantity')

        note = request.POST.get('note', '')

        # Step 3: Product ও Quantity সংখ্যা মিলানো
        if len(product_list) != len(quantity_list):
            messages.error(request, 'Invalid Return Data')
            return redirect('salereturn', id=id)

        if not product_list:
            messages.error(request, 'Please Select Product')
            return redirect('salereturn', id=id)

        # Step 4: Return করার আগে সব হিসাব যাচাই
        return_data = []
        total_return_amount = Decimal('0.00')

        for product_id, quantity_value in zip(
            product_list, quantity_list
        ):

            try:
                quantity = Decimal(quantity_value)

                if quantity <= 0:
                    raise ValueError

                product = Product.objects.get(id=product_id)

                # এই Invoice-এ Product কত পিস বিক্রি হয়েছিল
                sale_item = SaleItems.objects.get(
                    sale=sale_obj,
                    product=product
                )

                sold_quantity = sale_item.quantity

                # আগে কত পিস Return হয়েছে
                already_returned = (
                    SaleReturnitem.objects.filter(
                        salereturn__salereturn=sale_obj,
                        product=product
                    ).aggregate(
                        total=Sum('quantity')
                    )['total'] or Decimal('0')
                )

                # এখন কত পিস Return করা যাবে
                remaining_quantity = (
                    sold_quantity - already_returned
                )

                if quantity > remaining_quantity:
                    messages.error(
                        request,
                        f'{product.name}: Only '
                        f'{remaining_quantity} pieces can be returned.'
                    )
                    return redirect('salereturn', id=id)

                # Sale-এর Discount বাদ দিয়ে প্রকৃত বিক্রয়মূল্য
                return_price = (
                    sale_item.sale_price - sale_item.discount
                )

                if return_price < 0:
                    messages.error(
                        request,
                        'Invalid Sale Discount'
                    )
                    return redirect('salereturn', id=id)

                # Refund Amount
                subtotal = quantity * return_price

                total_return_amount += subtotal

                return_data.append({
                    'product': product,
                    'quantity': quantity,
                    'price': return_price,
                    'subtotal': subtotal,
                })

            except (
                Product.DoesNotExist,
                SaleItems.DoesNotExist,
                ValueError,
                InvalidOperation
            ):
                messages.error(request, 'Invalid Product or Quantity')
                return redirect('salereturn', id=id)

        # Step 5: Return Invoice তৈরি
        return_obj = SaleReturn.objects.create(
            salereturn=sale_obj,
            rtn_amount=total_return_amount,
            note=note
        )

        # Step 6: Return Items তৈরি এবং Stock বৃদ্ধি
        for item in return_data:

            SaleReturnitem.objects.create(
                salereturn=return_obj,
                product=item['product'],
                quantity=item['quantity'],
                price=item['price'],
                subtotal=item['subtotal']
            )

            # Product Stock বৃদ্ধি
            product = item['product']
            product.quantity += item['quantity']
            product.save(update_fields=['quantity'])

        messages.success(
            request,
            'Sale Return Successfully Completed!'
        )

        return redirect('sale_list')

    # Step 7: GET Request
    sale_items = SaleItems.objects.filter(
        sale=sale_obj
    ).select_related('product')

    return render(request, 'salereturn.html', {
        'sale_obj': sale_obj,
        'sale_items': sale_items,
    })





@transaction.atomic
def salereturn_view(request):
    salereturn = SaleReturn.objects.all().order_by('-id')

    return render(request, 'salereturn_view.html', {
        'salereturn': salereturn
    })



