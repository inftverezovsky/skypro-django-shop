from pathlib import Path

from django import forms

from .models import Product


class FeedbackForm(forms.Form):
    name = forms.CharField(
        label="Имя", max_length=80, widget=forms.TextInput(attrs={"class": "form-control"})
    )
    email = forms.EmailField(
        label="Электронная почта", widget=forms.EmailInput(attrs={"class": "form-control"})
    )
    message = forms.CharField(
        label="Сообщение", max_length=2000,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 5}),
    )


class ProductForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["description"].required = True
        self.fields["image"].required = True

    def clean_image(self):
        image = self.cleaned_data["image"]
        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Размер изображения не должен превышать 5 МБ.")
        formats = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP"}
        if formats.get(Path(image.name).suffix.lower()) != image.image.format:
            raise forms.ValidationError("Выберите JPEG, PNG или WebP с правильным расширением.")
        return image

    class Meta:
        model = Product
        fields = ("name", "category", "description", "price", "image")
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "price": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "image": forms.FileInput(attrs={
                "class": "form-control", "accept": "image/jpeg,image/png,image/webp",
            }),
        }
