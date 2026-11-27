from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Profile, NationalAddress

class UserRegistrationForm(UserCreationForm):
    full_name = forms.CharField(max_length=150, required=True, label='الاسم الكامل', widget=forms.TextInput(attrs={'placeholder': 'أدخلي اسمكِ الكامل', 'class': 'w-full rounded-xl border border-line bg-paper px-4 py-3 text-plum focus:outline-wine'}))
    email = forms.EmailField(required=True, label='البريد الإلكتروني', widget=forms.EmailInput(attrs={'placeholder': 'name@example.com', 'class': 'w-full rounded-xl border border-line bg-paper px-4 py-3 text-plum focus:outline-wine'}))
    phone = forms.CharField(max_length=20, required=True, label='رقم الجوال', widget=forms.TextInput(attrs={'placeholder': '05xxxxxxxx', 'class': 'w-full rounded-xl border border-line bg-paper px-4 py-3 text-plum focus:outline-wine'}))

    class Meta:
        model = User
        fields = ('username', 'full_name', 'email', 'phone')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'placeholder': 'اسم المستخدم بالإنجليزية', 'class': 'w-full rounded-xl border border-line bg-paper px-4 py-3 text-plum focus:outline-wine'})

    def save(self, commit=True):
        user = super().save(commit=False)
        names = self.cleaned_data['full_name'].strip().split(' ', 1)
        user.first_name = names[0]
        user.last_name = names[1] if len(names) > 1 else ''
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            user.profile.phone = self.cleaned_data['phone']
            user.profile.save()
        return user


class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(label='اسم المستخدم أو البريد الإلكتروني', widget=forms.TextInput(attrs={'placeholder': 'اسم المستخدم أو البريد', 'class': 'w-full rounded-xl border border-line bg-paper px-4 py-3 text-plum focus:outline-wine'}))
    password = forms.CharField(label='كلمة المرور', widget=forms.PasswordInput(attrs={'placeholder': '••••••••', 'class': 'w-full rounded-xl border border-line bg-paper px-4 py-3 text-plum focus:outline-wine'}))


class ProfileUpdateForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, required=True, label='الاسم الأول', widget=forms.TextInput(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-3 text-plum focus:outline-wine'}))
    last_name = forms.CharField(max_length=150, required=False, label='اسم العائلة', widget=forms.TextInput(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-3 text-plum focus:outline-wine'}))
    email = forms.EmailField(required=True, label='البريد الإلكتروني', widget=forms.EmailInput(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-3 text-plum focus:outline-wine'}))

    class Meta:
        model = Profile
        fields = ('phone', 'avatar')
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-3 text-plum focus:outline-wine'}),
            'avatar': forms.FileInput(attrs={'class': 'w-full text-sm text-plum file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blush file:text-wine hover:file:bg-petal'}),
        }


class NationalAddressForm(forms.ModelForm):
    class Meta:
        model = NationalAddress
        fields = ('full_name', 'phone', 'city', 'district', 'street', 'national_address', 'details', 'is_default')
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-2.5 text-plum focus:outline-wine', 'placeholder': 'اسم المستلم الثلاثي'}),
            'phone': forms.TextInput(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-2.5 text-plum focus:outline-wine', 'placeholder': '05xxxxxxxx'}),
            'city': forms.TextInput(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-2.5 text-plum focus:outline-wine', 'placeholder': 'الرياض، جدة، الدمام...'}),
            'district': forms.TextInput(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-2.5 text-plum focus:outline-wine', 'placeholder': 'اسم الحي'}),
            'street': forms.TextInput(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-2.5 text-plum focus:outline-wine', 'placeholder': 'اسم الشارع الرئيسي'}),
            'national_address': forms.TextInput(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-2.5 text-plum focus:outline-wine', 'placeholder': 'مثال: RMBB2839'}),
            'details': forms.Textarea(attrs={'class': 'w-full rounded-xl border border-line bg-paper px-4 py-2.5 text-plum focus:outline-wine', 'rows': 2, 'placeholder': 'رقم المبنى، الشقة، أو علامة مميزة'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'h-4 w-4 rounded accent-wine'}),
        }

