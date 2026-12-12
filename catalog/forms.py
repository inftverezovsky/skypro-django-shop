from django import forms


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
