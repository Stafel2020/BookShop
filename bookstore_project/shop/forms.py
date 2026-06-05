from django import forms
from .models import Order

class OrderForm(forms.ModelForm):
    phone = forms.CharField(max_length=20, required=True, label="Телефон")
    class Meta:
        model = Order
        fields = ['address', 'payment_method']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
            'payment_method': forms.RadioSelect(choices=Order.PAYMENT_CHOICES),
        }

class SUSForm(forms.Form):
    q1 = forms.ChoiceField(
        label='1. Я думаю, что хотел бы использовать этот интерфейс часто',
        choices=[(1, '1 – Полностью не согласен'), (2, '2'), (3, '3'), (4, '4'), (5, '5 – Полностью согласен')],
        widget=forms.RadioSelect
    )
    q2 = forms.ChoiceField(
        label='2. Я нахожу интерфейс излишне сложным',
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        widget=forms.RadioSelect
    )
    q3 = forms.ChoiceField(
        label='3. Я считаю интерфейс простым в использовании',
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        widget=forms.RadioSelect
    )
    q4 = forms.ChoiceField(
        label='4. Мне понадобилась бы помощь технического специалиста, чтобы использовать интерфейс',
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        widget=forms.RadioSelect
    )
    q5 = forms.ChoiceField(
        label='5. Я считаю, что различные функции интерфейса хорошо интегрированы',
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        widget=forms.RadioSelect
    )
    q6 = forms.ChoiceField(
        label='6. Я заметил много противоречий в интерфейсе',
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        widget=forms.RadioSelect
    )
    q7 = forms.ChoiceField(
        label='7. Я представляю, что большинство людей научатся использовать интерфейс очень быстро',
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        widget=forms.RadioSelect
    )
    q8 = forms.ChoiceField(
        label='8. Я нахожу интерфейс громоздким в использовании',
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        widget=forms.RadioSelect
    )
    q9 = forms.ChoiceField(
        label='9. Я чувствовал себя уверенно, используя интерфейс',
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        widget=forms.RadioSelect
    )
    q10 = forms.ChoiceField(
        label='10. Мне нужно было освоить множество вещей, прежде чем я смог начать работать с интерфейсом',
        choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')],
        widget=forms.RadioSelect
    )