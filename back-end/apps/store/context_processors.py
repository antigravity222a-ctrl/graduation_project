from .models import Category, SiteSetting

def store_settings_processor(request):
    categories = Category.objects.filter(is_active=True).order_by('sort_order')
    return {
        'nav_categories': categories,
        'store_whatsapp': 'https://api.whatsapp.com/send/?phone=966503582467&text&type=phone_number&app_absent=0',
        'store_tiktok': 'https://www.tiktok.com/@abay_a.t',
        'store_instagram': 'https://www.instagram.com/abay_a.t',
        'commercial_reg': '7052796849',
    }

