from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    telephone = forms.CharField(max_length=20, required=True)
    region = forms.CharField(max_length=100, required=False)
    date_naissance = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email',
                  'telephone', 'region', 'date_naissance', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email          = self.cleaned_data['email']
        user.first_name     = self.cleaned_data['first_name']
        user.last_name      = self.cleaned_data['last_name']
        user.telephone      = self.cleaned_data['telephone']
        user.region         = self.cleaned_data.get('region', '')
        user.date_naissance = self.cleaned_data.get('date_naissance')
        user.role           = User.Role.CLIENT
        if commit:
            user.save()
        return user
