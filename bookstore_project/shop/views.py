import re
import time
import random
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Book, Cart, CartItem, Order, OrderItem, ErrorLog, SUSResponse
from .forms import OrderForm, SUSForm

# -------------------------------------------------------------------
# A/B helper – случайное назначение варианта по сессии (50/50)
# -------------------------------------------------------------------
def get_variant(request):
    if 'ab_variant' not in request.session:
        request.session['ab_variant'] = random.choice(['A', 'B'])
    return request.session['ab_variant']

def get_template_name(request, base_name):
    """
    Формирует путь к шаблону:
    - для варианта 'A': shop/option_a/catalog_A.html
    - для варианта 'B': shop/option_b/catalog_B.html
    """
    variant = get_variant(request)                     # 'A' или 'B'
    folder = f'option_{variant.lower()}'               # 'option_a' или 'option_b'
    filename = f'{base_name}_{variant}.html'           # 'catalog_A.html', 'cart_B.html' и т.д.
    return f'shop/{folder}/{filename}'

# -------------------------------------------------------------------
# Корзина
# -------------------------------------------------------------------
def get_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart
    return None

# -------------------------------------------------------------------
# Каталог книг
# -------------------------------------------------------------------
def catalog(request):
    books = Book.objects.all()
    return render(request, get_template_name(request, 'catalog'), {'books': books})

# -------------------------------------------------------------------
# Работа с корзиной
# -------------------------------------------------------------------
@login_required
def add_to_cart(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    cart = get_cart(request)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, book=book)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f'Книга "{book.title}" добавлена в корзину')
    return redirect('catalog')

@login_required
def cart_view(request):
    cart = get_cart(request)
    items = cart.items.all() if cart else []
    total = sum(item.total_price for item in items)
    return render(request, get_template_name(request, 'cart'), {
        'cart_items': items,
        'total': total,
    })

@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    return redirect('cart')

@login_required
def update_cart(request, item_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()
    return redirect('cart')

# -------------------------------------------------------------------
# Оформление заказа (метрики и логирование ошибок)
# -------------------------------------------------------------------
@login_required
def checkout(request):
    cart = get_cart(request)
    if not cart or cart.items.count() == 0:
        return redirect('catalog')

    session_start = request.session.get('session_start_time')
    if not session_start:
        session_start = time.time()
        request.session['session_start_time'] = session_start

    error_count = request.session.get('checkout_errors', 0)

    if request.method == 'POST':
        form = OrderForm(request.POST)
        phone = request.POST.get('phone', '')

        phone_pattern = re.compile(r'^(\+7|8)?[\s\-]?\(?[0-9]{3}\)?[\s\-]?[0-9]{3}[\s\-]?[0-9]{2}[\s\-]?[0-9]{2}$')
        if not phone_pattern.match(phone):
            error_count += 1
            request.session['checkout_errors'] = error_count
            ErrorLog.objects.create(
                user=request.user,
                session_key=request.session.session_key,
                variant=get_variant(request),
                page='checkout',
                element='phone',
                error_type='invalid_phone',
                error_message=f'Введён номер телефона: {phone}'
            )
            messages.error(request, 'Неверный формат телефона. Используйте +7XXXXXXXXXX или 8XXXXXXXXXX.')
            return render(request, get_template_name(request, 'checkout'), {'form': form})

        if form.is_valid():
            order = Order.objects.create(
                user=request.user,
                address=form.cleaned_data['address'],
                payment_method=form.cleaned_data['payment_method'],
                variant=get_variant(request),
                task_time=time.time() - session_start,
                errors=error_count,
                completed=True
            )
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    book=item.book,
                    quantity=item.quantity,
                    price=item.book.price
                )
            cart.items.all().delete()
            request.session['checkout_errors'] = 0
            messages.success(request, 'Заказ оформлен! Пожалуйста, оцените удобство интерфейса.')
            return redirect('sus', order_id=order.id)
    else:
        form = OrderForm(initial={'payment_method': 'cash'})

    return render(request, get_template_name(request, 'checkout'), {
        'form': form,
        'cart': cart,
        'total': cart.total_price,
    })

# -------------------------------------------------------------------
# SUS-анкетирование
# -------------------------------------------------------------------
@login_required
def sus_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if SUSResponse.objects.filter(order=order).exists():
        messages.warning(request, 'Вы уже оценили этот заказ.')
        return redirect('catalog')

    if request.method == 'POST':
        form = SUSForm(request.POST)
        if form.is_valid():
            SUSResponse.objects.create(
                user=request.user,
                session_key=request.session.session_key,
                variant=order.variant,
                order=order,
                q1=form.cleaned_data['q1'],
                q2=form.cleaned_data['q2'],
                q3=form.cleaned_data['q3'],
                q4=form.cleaned_data['q4'],
                q5=form.cleaned_data['q5'],
                q6=form.cleaned_data['q6'],
                q7=form.cleaned_data['q7'],
                q8=form.cleaned_data['q8'],
                q9=form.cleaned_data['q9'],
                q10=form.cleaned_data['q10'],
            )
            messages.success(request, 'Спасибо за вашу оценку!')
            return redirect('catalog')
    else:
        form = SUSForm()
    return render(request, get_template_name(request, 'sus'), {'form': form, 'order': order})

# -------------------------------------------------------------------
# Регистрация
# -------------------------------------------------------------------
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            Cart.objects.get_or_create(user=user)
            return redirect('catalog')
        else:
            ErrorLog.objects.create(
                user=None,
                session_key=request.session.session_key or '',
                variant=get_variant(request),
                page='register',
                element='form',
                error_type='registration_failed',
                error_message=f"Ошибки: {form.errors.as_json()}"
            )
            messages.error(request, 'Ошибка регистрации. Проверьте введённые данные.')
    else:
        form = UserCreationForm()
    return render(request, get_template_name(request, 'register'), {'form': form})

# -------------------------------------------------------------------
# Вход
# -------------------------------------------------------------------
def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('catalog')
        else:
            ErrorLog.objects.create(
                user=None,
                session_key=request.session.session_key or '',
                variant=get_variant(request),
                page='login',
                element='form',
                error_type='invalid_credentials',
                error_message=f"Попытка входа с username={request.POST.get('username')}"
            )
            messages.error(request, 'Неверное имя пользователя или пароль.')
    else:
        form = AuthenticationForm()
    return render(request, get_template_name(request, 'login'), {'form': form})

def user_logout(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect('catalog')

# -------------------------------------------------------------------
# Логирование ошибок с клиентской стороны
# -------------------------------------------------------------------
@csrf_exempt
@require_http_methods(['POST'])
def log_error(request):
    try:
        data = json.loads(request.body)
        page = data.get('page', 'unknown')
        element = data.get('element', 'unknown')
        error_type = data.get('error_type', 'unknown')
        error_message = data.get('error_message', '')

        ErrorLog.objects.create(
            user=request.user if request.user.is_authenticated else None,
            session_key=request.session.session_key or '',
            variant=get_variant(request),
            page=page,
            element=element,
            error_type=error_type,
            error_message=error_message,
        )
        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
@require_http_methods(['POST'])
def log_timing(request):
    try:
        data = json.loads(request.body)
        page = data.get('page')
        action = data.get('action')
        element = data.get('element', '')
        duration = data.get('duration')

        TimingLog.objects.create(
            user=request.user if request.user.is_authenticated else None,
            session_key=request.session.session_key or '',
            variant=get_variant(request),
            page=page,
            action=action,
            element=element,
            duration=duration,
        )
        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)