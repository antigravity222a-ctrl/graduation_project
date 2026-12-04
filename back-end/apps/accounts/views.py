from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import UserRegistrationForm, CustomAuthenticationForm, ProfileUpdateForm, NationalAddressForm
from .models import NationalAddress

def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:profile')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'مرحباً بكِ يا {user.first_name}! تم إنشاء حسابكِ بنجاح.')
            return redirect('accounts:profile')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:profile')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'أهلاً بعودتكِ، {user.get_full_name() or user.username}!')
            next_url = request.POST.get('next') or request.GET.get('next') or ''
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect('accounts:profile')
        else:
            messages.error(request, 'اسم المستخدم أو كلمة المرور غير صحيحة.')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'تم تسجيل خروجكِ بنجاح.')
    return redirect('store:index')


@login_required
def profile_view(request):
    user = request.user
    profile = user.profile
    addresses = user.addresses.all()
    
    if request.method == 'POST':
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if profile_form.is_valid():
            user.first_name = profile_form.cleaned_data['first_name']
            user.last_name = profile_form.cleaned_data['last_name']
            user.email = profile_form.cleaned_data['email']
            user.save()
            profile_form.save()
            messages.success(request, 'تم حفظ تعديلات الملف الشخصي.')
            return redirect('accounts:profile')
    else:
        profile_form = ProfileUpdateForm(instance=profile, initial={
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
        })
    
    address_form = NationalAddressForm()
    return render(request, 'accounts/profile.html', {
        'profile_form': profile_form,
        'address_form': address_form,
        'addresses': addresses,
    })


@login_required
def address_add_view(request):
    if request.method == 'POST':
        form = NationalAddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            messages.success(request, 'تمت إضافة العنوان بنجاح.')
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'id': address.id, 'summary': str(address)})
            return redirect('accounts:profile')
        else:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    return redirect('accounts:profile')


@login_required
def address_delete_view(request, address_id):
    address = get_object_or_404(NationalAddress, id=address_id, user=request.user)
    if request.method == 'POST':
        address.delete()
        messages.success(request, 'تم حذف العنوان.')
    return redirect('accounts:profile')


@login_required
def api_addresses_view(request):
    addresses = request.user.addresses.all()
    data = [{
        'id': addr.id,
        'full_name': addr.full_name,
        'phone': addr.phone,
        'city': addr.city,
        'district': addr.district,
        'street': addr.street,
        'national_address': addr.national_address,
        'details': addr.details,
        'is_default': addr.is_default,
    } for addr in addresses]
    return JsonResponse({'addresses': data})

