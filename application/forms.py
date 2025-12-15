from django import forms
from application.models import Sample


class EnrollForm(forms.ModelForm):
    class Meta:
        model = Sample
        fields = ["name", "sample"]


class QuestionairForm(forms.Form):
    wdyt = forms.CharField(max_length=200)
    is_accurate = forms.BooleanField()
    accuracy = forms.CharField(max_length=10)
