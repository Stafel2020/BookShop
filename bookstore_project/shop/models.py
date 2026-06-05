from django.db import models
from django.contrib.auth.models import User

# Модель книги (IT-литература)
class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2)
    cover_url = models.URLField(blank=True, null=True)  # можно позже заменить на ImageField
    category = models.CharField(max_length=50, default='IT')

    def __str__(self):
        return self.title

# Корзина (связь с пользователем)
class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_price(self):
        return sum(item.total_price for item in self.items.all())

    def __str__(self):
        return f"Cart of {self.user.username}"

# Элемент корзины (книга + количество)
class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def total_price(self):
        return self.book.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.book.title}"

# Заказ (после оформления)
class Order(models.Model):
    PAYMENT_CHOICES = [
        ('cash', 'Наличными при получении'),
        ('card', 'Картой при получении'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    address = models.TextField()
    payment_method = models.CharField(max_length=10, choices=PAYMENT_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default=False)   # статус оплаты (у нас просто завершён)
    # Метрики A/B-теста
    variant = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B')])
    task_time = models.FloatField(null=True, blank=True)   # время от начала сессии до оформления
    errors = models.IntegerField(default=0)                # количество ошибок при заполнении формы
    # Связь с книгами (через отдельную модель)
    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"

# Товары в заказе (слепок состава корзины на момент заказа)
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=6, decimal_places=2)  # цена на момент заказа

    def __str__(self):
        return f"{self.quantity} x {self.book.title} in order #{self.order.id}"

class ErrorLog(models.Model):
    PAGE_CHOICES = [
        ('catalog', 'Каталог'),
        ('cart', 'Корзина'),
        ('checkout', 'Оформление'),
        ('login', 'Вход'),
        ('register', 'Регистрация'),
    ]
    ELEMENT_CHOICES = [
        ('phone', 'Телефон'),
        ('address', 'Адрес'),
        ('name', 'Имя'),
        ('payment', 'Способ оплаты'),
        ('submit', 'Кнопка отправки'),
        ('form_validation', 'Валидация формы'),
        ('unknown', 'Неизвестно'),
    ]
    user = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.SET_NULL)
    session_key = models.CharField(max_length=40, db_index=True)
    variant = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B')])
    page = models.CharField(max_length=20, choices=PAGE_CHOICES)
    element = models.CharField(max_length=30, choices=ELEMENT_CHOICES)
    error_type = models.CharField(max_length=100)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_page_display()} | {self.get_element_display()} | {self.error_type} | {self.created_at}"
    PAGE_CHOICES = [
        ('catalog', 'Каталог'),
        ('cart', 'Корзина'),
        ('checkout', 'Оформление'),
        ('login', 'Вход'),
        ('register', 'Регистрация'),
    ]
    ELEMENT_CHOICES = [
        ('phone', 'Телефон'),
        ('address', 'Адрес'),
        ('name', 'Имя'),
        ('payment', 'Способ оплаты'),
        ('submit', 'Кнопка отправки'),
        ('form_validation', 'Валидация формы'),
        ('unknown', 'Неизвестно'),
    ]
    user = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.SET_NULL)
    session_key = models.CharField(max_length=40, db_index=True)
    variant = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B')])
    page = models.CharField(max_length=20, choices=PAGE_CHOICES)
    element = models.CharField(max_length=30, choices=ELEMENT_CHOICES)
    error_type = models.CharField(max_length=100)  # например, 'invalid_phone', 'required_field'
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_page_display()} | {self.get_element_display()} | {self.error_type} | {self.created_at}"

class SUSResponse(models.Model):
    user = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.SET_NULL)
    session_key = models.CharField(max_length=40, db_index=True)
    variant = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B')])
    order = models.ForeignKey('Order', on_delete=models.CASCADE, related_name='sus_responses')
    q1 = models.IntegerField()
    q2 = models.IntegerField()
    q3 = models.IntegerField()
    q4 = models.IntegerField()
    q5 = models.IntegerField()
    q6 = models.IntegerField()
    q7 = models.IntegerField()
    q8 = models.IntegerField()
    q9 = models.IntegerField()
    q10 = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def score(self):
        sum_odd = (self.q1 - 1) + (self.q3 - 1) + (self.q5 - 1) + (self.q7 - 1) + (self.q9 - 1)
        sum_even = (5 - self.q2) + (5 - self.q4) + (5 - self.q6) + (5 - self.q8) + (5 - self.q10)
        total_raw = (sum_odd + sum_even) * 2.5
        return total_raw

    def __str__(self):
        return f"SUS for order {self.order.id} – {self.score:.1f}"

class TimingLog(models.Model):
    PAGE_CHOICES = [
        ('catalog', 'Каталог'),
        ('cart', 'Корзина'),
        ('checkout', 'Оформление'),
        ('sus', 'SUS-анкета'),
    ]
    ACTION_CHOICES = [
        ('enter', 'Вход на страницу'),
        ('exit', 'Выход со страницы'),
        ('field_focus', 'Фокус на поле'),
        ('field_blur', 'Потеря фокуса'),
        ('first_error', 'Первая ошибка'),
        ('error_correction', 'Исправление ошибки'),
        ('submit', 'Отправка формы'),
    ]
    user = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.SET_NULL)
    session_key = models.CharField(max_length=40, db_index=True)
    variant = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B')])
    page = models.CharField(max_length=20, choices=PAGE_CHOICES)
    action = models.CharField(max_length=30, choices=ACTION_CHOICES)
    element = models.CharField(max_length=50, blank=True)   # id поля, если action field_*
    duration = models.FloatField(null=True, blank=True)     # время в секундах
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_page_display()} | {self.get_action_display()} | {self.duration}s"