from django.shortcuts import render
from .forms import CheckForm
from .utils import (
    check_x_account_exists,
    check_tiktok_username,
    check_tiktok_email,
    check_tiktok_phone,
    check_leak,  # 🔹 додали LeakCheck
)

def home(request):
    result = None
    if request.method == "POST":
        form = CheckForm(request.POST)
        if form.is_valid():
            service = form.cleaned_data["service"]
            value = form.cleaned_data["value"]

            if service == "x":
                result = check_x_account_exists(value)
            elif service == "tiktok_username":
                result = check_tiktok_username(value)
            elif service == "tiktok_email":
                result = check_tiktok_email(value)
            elif service == "tiktok_phone":
                result = check_tiktok_phone(value)
            elif service == "leakcheck":
                result = check_leak(value)

    else:
        form = CheckForm()

    return render(request, "checker/home.html", {"form": form, "result": result})
