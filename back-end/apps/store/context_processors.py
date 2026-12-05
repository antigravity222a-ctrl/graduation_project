from .models import Category, SiteSetting


DEFAULT_SITE_SETTINGS = {
    'store_whatsapp': 'https://api.whatsapp.com/send/?phone=966503582467&text&type=phone_number&app_absent=0',
    'store_tiktok': 'https://www.tiktok.com/@abay_a.t',
    'store_instagram': 'https://www.instagram.com/abay_a.t',
    'commercial_reg': '7052796849',
    'seo_title': 'متجر يارا | YARA Senior — منتجات التخرج',
    'seo_description': 'طقم التخرج، القبعة والوشاح، جاكيت وهودي السينيور، وبروشات مخصصة — إطلالتك في التخرج تبدأ من يارا YARA.',
    'marquee_text_1': 'شحن إلى جميع أنحاء المملكة والخليج',
    'marquee_text_2': 'خصم خاص لطلبات دفعات التخرج الجماعية!',
    'marquee_text_3': 'خصّصي جاكيت وهودي التخرج باسمكِ وتطريزكِ',
    'bank_name': 'مصرف الراجحي (Al Rajhi Bank)',
    'bank_account_name': 'مؤسسة منيره مداوي الشهراني',
    'bank_iban': 'SA0380000456608010101234',
    'bank_account_number': '456608010101234',
    'free_shipping_threshold': '0',
}


def store_settings_processor(request):
    categories = Category.objects.filter(is_active=True).order_by('sort_order')
    db_settings = {s.key: s.value for s in SiteSetting.objects.filter(key__in=DEFAULT_SITE_SETTINGS.keys())}
    result = {'nav_categories': categories}
    for key, default_val in DEFAULT_SITE_SETTINGS.items():
        result[key] = db_settings.get(key) or default_val
    return result
