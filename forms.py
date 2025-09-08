
from django import forms
from .models import Article

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ['title','authors','abstract','keywords','subject','volume','pdf']
