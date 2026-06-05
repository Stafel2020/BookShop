import math
from django.core.management.base import BaseCommand
from shop.models import Order, SUSResponse, TimingLog
from django.contrib.auth.models import User

try:
    from scipy import stats
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

class Command(BaseCommand):
    help = 'Рассчитывает статистическую значимость различий между вариантами A и B'

    def handle(self, *args, **options):
        if not SCIPY_AVAILABLE:
            self.stdout.write(self.style.ERROR('Библиотека scipy не установлена. Выполните: pip install scipy'))
            return

        # ---- 1. Время выполнения заказа (task_time) ----
        orders_a = Order.objects.filter(variant='A', task_time__isnull=False)
        orders_b = Order.objects.filter(variant='B', task_time__isnull=False)
        times_a = [o.task_time for o in orders_a]
        times_b = [o.task_time for o in orders_b]

        if len(times_a) > 1 and len(times_b) > 1:
            t_stat, p_val = stats.ttest_ind(times_a, times_b, equal_var=False)
            self.stdout.write(f"\n=== Время выполнения заказа (task_time) ===")
            self.stdout.write(f"Среднее время (A): {sum(times_a)/len(times_a):.2f} сек (n={len(times_a)})")
            self.stdout.write(f"Среднее время (B): {sum(times_b)/len(times_b):.2f} сек (n={len(times_b)})")
            self.stdout.write(f"t-тест: t = {t_stat:.4f}, p-value = {p_val:.4f}")
            if p_val < 0.05:
                self.stdout.write(self.style.SUCCESS("→ Различие статистически значимо (p < 0.05)"))
            else:
                self.stdout.write("→ Различие не значимо (p >= 0.05)")
        else:
            self.stdout.write("\nНедостаточно данных для t-теста времени выполнения заказа.")

        # ---- 2. SUS-оценки ----
        sus_responses = SUSResponse.objects.all()
        sus_a = [r.score for r in sus_responses if r.variant == 'A' and r.score is not None]
        sus_b = [r.score for r in sus_responses if r.variant == 'B' and r.score is not None]

        if len(sus_a) > 1 and len(sus_b) > 1:
            t_stat, p_val = stats.ttest_ind(sus_a, sus_b, equal_var=False)
            self.stdout.write(f"\n=== SUS-оценки ===")
            self.stdout.write(f"Средний SUS (A): {sum(sus_a)/len(sus_a):.1f} (n={len(sus_a)})")
            self.stdout.write(f"Средний SUS (B): {sum(sus_b)/len(sus_b):.1f} (n={len(sus_b)})")
            self.stdout.write(f"t-тест: t = {t_stat:.4f}, p-value = {p_val:.4f}")
            if p_val < 0.05:
                self.stdout.write(self.style.SUCCESS("→ Различие статистически значимо (p < 0.05)"))
            else:
                self.stdout.write("→ Различие не значимо (p >= 0.05)")
        else:
            self.stdout.write("\nНедостаточно данных для t-теста SUS.")

        # ---- 3. Доля заказов с ошибками (ошибка в телефоне) ----
        error_a = [1 if o.errors > 0 else 0 for o in orders_a]
        error_b = [1 if o.errors > 0 else 0 for o in orders_b]

        if len(error_a) > 0 and len(error_b) > 0:
            prop_a = sum(error_a) / len(error_a)
            prop_b = sum(error_b) / len(error_b)
            p_pool = (sum(error_a) + sum(error_b)) / (len(error_a) + len(error_b))
            se = math.sqrt(p_pool * (1 - p_pool) * (1/len(error_a) + 1/len(error_b)))
            if se > 0:
                z = (prop_b - prop_a) / se
                p_val_z = 2 * (1 - stats.norm.cdf(abs(z)))
                self.stdout.write(f"\n=== Ошибки при оформлении ===")
                self.stdout.write(f"Доля заказов с ошибками (A): {prop_a:.2%} (n={len(error_a)})")
                self.stdout.write(f"Доля заказов с ошибками (B): {prop_b:.2%} (n={len(error_b)})")
                self.stdout.write(f"z-тест: z = {z:.4f}, p-value = {p_val_z:.4f}")
                if p_val_z < 0.05:
                    self.stdout.write(self.style.SUCCESS("→ Различие статистически значимо (p < 0.05)"))
                else:
                    self.stdout.write("→ Различие не значимо (p >= 0.05)")
            else:
                self.stdout.write("\nНулевая стандартная ошибка (нет различий).")

       
        # ---- 5. Общая статистика по числу записей ----
        self.stdout.write(f"\n=== Общее число записей ===")
        self.stdout.write(f"Всего заказов: {Order.objects.count()}")
        self.stdout.write(f"Заказов A: {orders_a.count()}, B: {orders_b.count()}")
        self.stdout.write(f"Всего SUS-ответов: {sus_responses.count()}")
        self.stdout.write(f"Всего timing-событий: {TimingLog.objects.count()}")