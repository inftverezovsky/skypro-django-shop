from django.contrib import messages
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import FeedbackForm, ProductForm
from .models import Contact, Product


def home(request):
    products = Product.objects.all().order_by("-created_at", "-pk")
    for product in products[:5]:
        print(product)
    page = Paginator(products, 3).get_page(request.GET.get("page"))
    return render(request, "catalog/home.html", {"page_obj": page})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "catalog/product_detail.html", {"product": product})


def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            return redirect("catalog:product_detail", pk=product.pk)
    else:
        form = ProductForm()
    return render(request, "catalog/product_form.html", {"form": form})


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
