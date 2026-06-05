from django.core.management.base import BaseCommand
from shop.models import Book

class Command(BaseCommand):
    help = 'Create 10 IT books'

    def handle(self, *args, **options):
        books_data = [
            ("Clean Code", "Robert C. Martin", "Советы по написанию чистого кода", 1200.00),
            ("The Pragmatic Programmer", "David Thomas, Andrew Hunt", "Философия программирования", 1500.00),
            ("Design Patterns", "Erich Gamma et al.", "Паттерны объектно-ориентированного проектирования", 1800.00),
            ("Introduction to Algorithms", "Cormen et al.", "Алгоритмы и структуры данных", 2500.00),
            ("You Don't Know JS", "Kyle Simpson", "Глубокое погружение в JavaScript", 1300.00),
            ("Python Crash Course", "Eric Matthes", "Быстрый старт в Python", 1100.00),
            ("Django for Beginners", "William S. Vincent", "Создание веб-приложений на Django", 1400.00),
            ("Fluent Python", "Luciano Ramalho", "Продвинутый Python", 1600.00),
            ("Refactoring", "Martin Fowler", "Улучшение существующего кода", 1700.00),
            ("The Mythical Man-Month", "Frederick Brooks", "О управлении программными проектами", 1000.00),
        ]
        for title, author, desc, price in books_data:
            Book.objects.get_or_create(
                title=title,
                defaults={
                    'author': author,
                    'description': desc,
                    'price': price,
                }
            )
        self.stdout.write(self.style.SUCCESS('10 books created'))