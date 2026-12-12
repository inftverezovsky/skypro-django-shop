from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Product


class Command(BaseCommand):
    help = "Удаляет товары и категории и загружает учебный каталог из фикстур."

    @transaction.atomic
    def handle(self, *args, **options):
        Product.objects.all().delete()
        Category.objects.all().delete()
        call_command("loaddata", "categories.json", "products.json", stdout=self.stdout)
