from django import forms

class CheckForm(forms.Form):
    SERVICE_CHOICES = [
        ("x", "Перевірка X"),
        ("tiktok_username", "TikTok (username)"),
        ("tiktok_email", "TikTok (email)"),
        ("tiktok_phone", "TikTok (телефон)"),
        ("leakcheck", "LeakCheck (злиті бази)"),
    ]
    service = forms.ChoiceField(choices=SERVICE_CHOICES, label="Сервіс")
    value = forms.CharField(max_length=255, label="Значення для перевірки")
