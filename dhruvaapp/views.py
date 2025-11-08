from django.shortcuts import render, redirect, get_object_or_404
from .models import User, Category, SubCategory, Product,Cart,Contact,ShippingAddress, Order, OrderItem
from django.contrib import messages
from django.contrib.auth.models import auth
from django.contrib.auth import authenticate,login as log, logout
from django.http import JsonResponse
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required


# Create your views here.
def index(request):
    categories = Category.objects.all()
    return render(request, 'index.html', {'categories': categories})

def userlogin(request):
    return render(request, 'userlogin.html')

def userregister(request):
    return render(request, 'userregister.html')

def user_register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('userregister')
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('userregister')
        user = User(
            name=name,
            username=username,
            email=email,
            phone=phone,
            password=password
        )
        user.save()
        send_mail(
                subject="Registeration",
        message=f"Hi {user.name},\n\n"
                f"You have successfully registered in dhruva drapes\n\n"
                f"Regards,Dhruva Drapes",
        from_email="haripriyaviswanathan78@gmail.com",
        recipient_list=[email],
        fail_silently=False,
            )
        return render(request, 'userlogin.html')

    return render(request, 'userregister.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = User.objects.filter(username=username, password=password).first()

        if user:
            request.session['user_id'] = user.id
            request.session['username'] = user.username
            request.session['name'] = user.name

            return redirect('index')

        else:
            messages.error(request, 'Invalid username or password ❌')
            return redirect('user_login')

    return render(request, 'userlogin.html')

    
def user_logout(request):
    request.session.flush()
    messages.success(request, "You have been logged out.")
    return redirect('userlogin')     
  
def user_dashboard(request):
    return render(request, 'userdashboard.html')


def adminlogin(request):
    return render(request, 'adminlogin.html')

def admindashboard(request):
    id = request.session.get('id')
    username = request.session.get('username')
    return render(request,'admindashboard.html',{'id':id,'username':username})
def adminlogout(request):
    logout(request)
    return redirect('adminlogin')

def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = auth.authenticate(username=username,password=password)
        if user is not None:
            auth.login(request,user)
            request.session['id'] = user.id
            request.session['username'] = user.username
            request.session['password'] = user.password
            return redirect('admindashboard')
        else:
            messages.error(request, 'Invalid username or password')
            return redirect('adminlogin')
        
    else:
        return render(request,'adminlogin.html')

def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('name')

        if not Category.objects.filter(name=name).exists():
            category = Category(name=name)
            category.save()
        
    return render(request,'add_category.html')

def add_subcategory(request):
    categories = Category.objects.all()
    if request.method == 'POST':
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        category = Category.objects.get(id=category_id)
        subcategory = SubCategory(category=category, name=name)
        if not SubCategory.objects.filter(name=name, category=category).exists():
            subcategory = SubCategory(name=name, category=category)
            subcategory.save()

    return render(request, 'add_subcategory.html', {'categories': categories})

def view_category(request):
    categories = Category.objects.all()
    return render(request, 'view_category.html', {'categories': categories})

def delete_category(request,pk):
    cr = Category.objects.get(id=pk)
    cr.delete() 
    return redirect('view_category')


def add_product(request):
    categories = Category.objects.all()
    subcategories = SubCategory.objects.all()

    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        description = request.POST.get('description')
        image = request.FILES.get('image')
        category_id = request.POST.get('category')
        subcategory_id = request.POST.get('subcategory')

        if not (category_id and subcategory_id):
            messages.error(request, "Please select a valid category and subcategory.")
            return redirect('add_product')

        category = Category.objects.get(id=category_id)
        subcategory = SubCategory.objects.get(id=subcategory_id)

        product = Product(
            category=category,
            subcategory=subcategory,
            name=name,
            price=price,
            description=description,
            image=image
        )
        product.save()
        messages.success(request, "✅ Product added successfully!")
        return redirect('add_product')

    return render(request, 'add_product.html', {
        'categories': categories,
        'subcategories': subcategories
    })



def get_subcategories(request, category_id):
    subcategories = SubCategory.objects.filter(category_id=category_id).values('id', 'name')
    return JsonResponse({'subcategories': list(subcategories)})

def view_subcategory(request):
    subcategories = SubCategory.objects.all()
    return render(request, 'view_subcategory.html', {'subcategories': subcategories})
def delete_subcategory(request,pk):
    cr = SubCategory.objects.get(id=pk)
    cr.delete() 
    return redirect('view_subcategory')

def shop_subcategories(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    subcategories = SubCategory.objects.filter(category=category)
    return render(request, 'shop_subcategories.html', {
        'category': category,
        'subcategories': subcategories
    })

def view_products(request):
    products = Product.objects.all().order_by('-pub_date')
    return render(request, 'view_products.html', {'products': products})

def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    categories = Category.objects.all()

    if request.method == "POST":
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        subcategory_id = request.POST.get('subcategory')
        price = request.POST.get('price')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        category = get_object_or_404(Category, id=category_id)
        subcategory = get_object_or_404(SubCategory, id=subcategory_id)

        # update product
        product.name = name
        product.category = category
        product.subcategory = subcategory
        product.price = price
        product.description = description
        if image:
            product.image = image  # only update if a new image is uploaded
        product.save()

        messages.success(request, "✅ Product updated successfully!")
        return redirect('view_products')

    # for GET request
    subcategories = SubCategory.objects.filter(category=product.category)
    return render(request, 'edit_product.html', {
        'product': product,
        'categories': categories,
        'subcategories': subcategories
    })


def subcategory_products(request, subcategory_id):
    subcategory = get_object_or_404(SubCategory, id=subcategory_id)
    products = Product.objects.filter(subcategory=subcategory).order_by('-pub_date')
    return render(request, 'view_products_by_subcategory.html', {
        'subcategory': subcategory,
        'products': products
    })

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'product_detail.html', {'product': product})


def view_cart(request):
   
    return render(request, 'cart.html')

def category_products(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category).order_by('-pub_date')
    return render(request, 'view_products_by_category.html', {
        'category': category,
        'products': products
    })

def search(request):
    query = request.GET.get('q', '')
    products = []
    if query: 
        products = Product.objects.filter(name__icontains=query) #name__icontains is used to search by name
    return render(request, 'search_results.html', {'products': products, 'query': query})

def delete_product(request,pk):
    cr = Product.objects.get(id=pk)
    cr.delete() 
    return redirect('view_products')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        Contact.objects.create(name=name, email=email, subject=subject, message=message)
        messages.success(request, "Thank you for contacting us! We'll get back to you soon.")
        return redirect('contact')

    return render(request, 'contact.html')

def edit_subcategory(request, subcategory_id):
    subcategory = get_object_or_404(SubCategory, id=subcategory_id)
    categories = Category.objects.all()

    if request.method == "POST":
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        category = get_object_or_404(Category, id=category_id)

        subcategory.name = name
        subcategory.category = category
        subcategory.save()

        messages.success(request, "✅ Subcategory updated successfully!")
        return redirect('view_subcategory')

    return render(request, 'edit_subcategory.html', {
        'subcategory': subcategory,
        'categories': categories
    })

def add_to_cart(request, product_id):
    user_id = request.session.get('user_id')
    if not user_id:
        messages.warning(request, "Please login to add items to your cart.")
        return redirect('userlogin')

    user = get_object_or_404(User, id=user_id)
    product = get_object_or_404(Product, id=product_id)

    cart_item, created = Cart.objects.get_or_create(user=user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
        messages.info(request, "Quantity updated in your cart.")
    else:
        messages.success(request, "Product added to your cart!")

    return redirect('product_detail', product_id=product_id)

def view_cart(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('userlogin')

    user = get_object_or_404(User, id=user_id)
    cart_items = Cart.objects.filter(user=user)

    total_price = sum(item.product.price * item.quantity for item in cart_items)

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })

def remove_from_cart(request, product_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('userlogin')

    user = get_object_or_404(User, id=user_id)
    product = get_object_or_404(Product, id=product_id)

    Cart.objects.filter(user=user, product=product).delete()
    messages.info(request, f"{product.name} removed from your cart.")
    return redirect('view_cart')


def checkout(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('userlogin')

    user = get_object_or_404(User, id=user_id)
    cart_items = Cart.objects.filter(user=user)

    if not cart_items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('view_cart')

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address_line = request.POST.get('address_line')
        city = request.POST.get('city')
        state = request.POST.get('state')
        pincode = request.POST.get('pincode')

        address = ShippingAddress.objects.create(
            user=user,
            full_name=full_name,
            phone=phone,
            address_line=address_line,
            city=city,
            state=state,
            pincode=pincode
        )

        total_price = sum(item.product.price * item.quantity for item in cart_items)
        order = Order.objects.create(user=user, address=address, total_price=total_price)

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        cart_items.delete() 

        messages.success(request, "🎉 Order placed successfully!")
        return redirect('user_dashboard')

    return render(request, 'checkout.html', {'cart_items': cart_items})

def user_dashboard(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('userlogin')

    name = request.session.get('name')  
    return render(request, 'user_dashboard.html', {'id': user_id, 'name': name})



def profile_view(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('userlogin')
    details = User.objects.get(id=user_id)
    return render(request, 'profile_view.html', {'details': details})

def user_orders(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('userlogin')
    orders = Order.objects.filter(user_id=user_id).order_by('-ordered_at')
    return render(request, 'user_orders.html', {'orders': orders})

def edit_profile(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('userlogin')
    details = User.objects.get(id=user_id)
    return render(request, 'edit_profile.html', {'details': details})

def edit_profile(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('userlogin')

    user = User.objects.get(id=user_id)

    if request.method == 'POST':
        user.name = request.POST.get('name')
        user.email = request.POST.get('email')
        user.phone = request.POST.get('phone')
        user.address = request.POST.get('address')
        user.city = request.POST.get('city')
        user.state = request.POST.get('state')
        user.pincode = request.POST.get('pincode')
        user.country = request.POST.get('country')
        user.save()

        request.session['name'] = user.name

        messages.success(request, "Profile updated successfully!")
        return redirect('profile_view')

    return render(request, 'edit_profile.html', {'user': user})

def order_details(request, order_id):
    order = Order.objects.get(id=order_id)
    order_items = OrderItem.objects.filter(order=order)

    for item in order_items:
        item.total = item.quantity * item.price

    return render(request, 'order_details.html', {
        'order': order,
        'order_items': order_items
    })
def user_delete(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('userlogin')
    user = User.objects.get(id=user_id)
    user.delete()
    return redirect('userlogin')

def admin_orders(request):
    
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')

    orders = Order.objects.select_related('user', 'address').order_by('-ordered_at')

    if search_query:
        orders = orders.filter(user__username__icontains=search_query)

    if status_filter:
        orders = orders.filter(status=status_filter)

    return render(request, 'admin_orders.html', {
        'orders': orders,
        'search_query': search_query,
        'status_filter': status_filter
    })


def admin_orders(request):
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('status')
        order = get_object_or_404(Order, id=order_id)
        order.status = new_status
        order.save()
        messages.success(request, "Order status updated successfully!")
        return redirect('admin_orders')  # Refresh page

    orders = Order.objects.select_related('user').order_by('-ordered_at')
    return render(request, 'admin_orders.html', {'orders': orders})

def admin_order_details(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order_items = OrderItem.objects.filter(order=order)
    return render(request, 'admin_order_details.html', {'order': order, 'order_items': order_items})

def increase_quantity(request, product_id):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        if not user_id:
            return redirect('userlogin')

        user = get_object_or_404(User, id=user_id)
        product = get_object_or_404(Product, id=product_id)

        cart_item = Cart.objects.filter(user=user, product=product).first()
        if cart_item:
            cart_item.quantity += 1
            cart_item.save()
            messages.success(request, f"Increased quantity of {product.name}.")

    return redirect('view_cart')


def decrease_quantity(request, product_id):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        if not user_id:
            return redirect('userlogin')

        user = get_object_or_404(User, id=user_id)
        product = get_object_or_404(Product, id=product_id)

        cart_item = Cart.objects.filter(user=user, product=product).first()
        if cart_item:
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
                messages.info(request, f"Decreased quantity of {product.name}.")
            else:
                cart_item.delete()
                messages.warning(request, f"{product.name} removed from your cart.")

    return redirect('view_cart')

def edit_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)

    if request.method == "POST":
        name = request.POST.get('name')
        category.name = name
        category.save()

        messages.success(request, "✅ Category updated successfully!")
        return render(request, 'edit_category.html')

    return render(request, 'edit_category.html', {
        'category': category
    })


def view_contacts(request):
    contacts = Contact.objects.all().order_by('-created_at')
    return render(request, 'view_contacts.html', {'contacts': contacts})