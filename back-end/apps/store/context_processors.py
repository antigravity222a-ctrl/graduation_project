from .models import Category, SiteSetting


DEFAULT_SITE_SETTINGS = {
    'store_whatsapp': 'https://api.whatsapp.com/send/?phone=966503582467&text&type=phone_number&app_absent=0',
    'store_tiktok': 'https://www.tiktok.com/@abay_a.t',
    'store_instagram': 'https://www.instagram.com/abay_a.t',
    'commercial_reg': '7052796849',
}


def store_settings_processor(request):
    categories = Category.objects.filter(is_active=True).order_by('sort_order')
    db_settings = {s.key: s.value for s in SiteSetting.objects.filter(key__in=DEFAULT_SITE_SETTINGS.keys())}
    return {
        'nav_categories': categories,
        'store_whatsapp': db_settings.get('store_whatsapp') or DEFAULT_SITE_SETTINGS['store_whatsapp'],
        'store_tiktok': db_settings.get('store_tiktok') or DEFAULT_SITE_SETTINGS['store_tiktok'],
        'store_instagram': db_settings.get('store_instagram') or DEFAULT_SITE_SETTINGS['store_instagram'],
        'commercial_reg': db_settings.get('commercial_reg') or DEFAULT_SITE_SETTINGS['commercial_reg'],
    }
