from django.contrib import admin
from .models import Book, Cart, CartItem, Order, OrderItem, ErrorLog, SUSResponse

class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'variant', 'created_at', 'task_time', 'errors', 'completed')
    list_filter = ('variant', 'completed', 'created_at')
    search_fields = ('user__username', 'address')
    readonly_fields = ('task_time', 'errors', 'variant', 'completed')
    ordering = ('-created_at',)

class ErrorLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'user', 'session_key', 'variant', 'page', 'element', 'error_type')
    list_filter = ('variant', 'page', 'element', 'error_type', 'created_at')
    search_fields = ('session_key', 'error_message')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

class SUSResponseAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'variant', 'order', 'score', 'created_at')
    list_filter = ('variant', 'created_at')
    readonly_fields = ('score',)
    ordering = ('-created_at',)

admin.site.register(Book)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem)
admin.site.register(ErrorLog, ErrorLogAdmin)
admin.site.register(SUSResponse, SUSResponseAdmin)

from .models import TimingLog

class TimingLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'user', 'variant', 'page', 'action', 'element', 'duration')
    list_filter = ('variant', 'page', 'action')
    ordering = ('-timestamp',)

