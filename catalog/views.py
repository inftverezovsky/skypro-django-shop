from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render

from .forms import FeedbackForm
from .models import Contact, Product


def home(request):
    for product in Product.objects.order_by("-created_at", "-pk")[:5]:
        print(product)
    return render(request, "catalog/home.html")


def contacts(request):
    form = FeedbackForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        data = form.cleaned_data
        send_mail(
            "Обратная связь с сайта «Листок»",
            f"{data['name']} ({data['email']})\n\n{data['message']}",
            "site@example.com",
            ["shop@example.com"],
        )
        messages.success(request, "Спасибо! Сообщение отправлено.")
        return redirect("catalog:contacts")
    context = {"form": form, "contacts": Contact.objects.all()}
    return render(request, "catalog/contacts.html", context)
