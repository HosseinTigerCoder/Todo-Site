from django import forms
from .models import User

class Signup_Form(forms.ModelForm):

    password = forms.CharField(label='کلمه عبور',widget=forms.PasswordInput)
    confirm_password = forms.CharField(label='تکرار کلمه عبور',widget=forms.PasswordInput)


    class Meta:
        model = User
        fields = ['phone','fullname','password','confirm_password']
        labels = {
            'phone':'شماره تلفن',
            'fullname':'نام کاربری',
        }
    
    def clean(self):
        cleaned_data = super().clean()

        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('confirm_password')

        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('کلمه های عبور یکی نیستند')

        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user