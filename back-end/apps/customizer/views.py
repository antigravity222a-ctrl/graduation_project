import json
import os
from decimal import Decimal
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import PricingConfig, JacketColor, RibbingPattern, JacketFont, PatchLibrary, JacketDraft, CustomUpload
from .services import PricingEngine

ALLOWED_UPLOAD_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.svg'}
MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

def choose_order_type_view(request):
    """عرض صفحة اختيار نوع الطلب: تصميم فردي، تصميم جماعي، أو الانضمام إلى طلب جماعي"""
    return render(request, 'customizer/choose_type.html')


def customizer_page_view(request):
    """عرض صفحة مخصص الجاكيتات التفاعلية"""
    colors = JacketColor.objects.filter(is_active=True).order_by('sort_order')
    ribbings = RibbingPattern.objects.filter(is_active=True)
    fonts = JacketFont.objects.filter(is_active=True)
    patches = PatchLibrary.objects.filter(is_active=True)
    pricing_matrix = PricingEngine.get_pricing_matrix()
    
    # تحويل مصفوفة الأسعار لقيم قابلة للتمثيل في JS
    pricing_json = {k: float(v) for k, v in pricing_matrix.items()}

    initial_draft = None
    draft_id = request.GET.get('draft_id')
    if draft_id and request.user.is_authenticated:
        draft_obj = JacketDraft.objects.filter(id=draft_id, user=request.user).first()
        if draft_obj:
            initial_draft = {'id': draft_obj.id, 'name': draft_obj.name, 'config': draft_obj.config}

    context = {
        'colors': colors,
        'ribbings': ribbings,
        'fonts': fonts,
        'patches': patches,
        'pricing_json': json.dumps(pricing_json),
        'initial_draft_json': json.dumps(initial_draft, ensure_ascii=False) if initial_draft else 'null',
    }
    return render(request, 'customizer/customizer.html', context)


@require_http_methods(["POST"])
def api_calculate_price(request):
    """نقطة نهاية AJAX لحساب السعر الفوري وإعادة التحقق منه"""
    try:
        data = json.loads(request.body)
        config = data.get('config', {})
        quantity = int(data.get('quantity', 1))
        
        calc = PricingEngine.calculate_single_jacket(config=config, quantity=quantity)
        
        return JsonResponse({
            'success': True,
            'base_unit_price': float(calc['base_unit_price']),
            'addons_total': float(calc['addons_total']),
            'final_single_price': float(calc['final_single_price']),
            'addons': [{ 'name': a['name'], 'price': float(a['price']) } for a in calc['addons']],
            'patch_count': calc['patch_count'],
            'extra_patches_count': calc['extra_patches_count'],
            'total_price': float(calc['final_single_price'] * quantity),
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


def api_colors(request):
    material = request.GET.get('material')
    colors = JacketColor.objects.filter(is_active=True)
    if material:
        colors = colors.filter(material=material)
    
    return JsonResponse({'colors': [
        {'id': c.id, 'material': c.material, 'name': c.name, 'hex': c.hex} for c in colors
    ]})


def api_fonts(request):
    fonts = JacketFont.objects.filter(is_active=True)
    return JsonResponse({'fonts': [
        {
            'id': f.id,
            'name': f.name,
            'family': f.font_family,
            'is_arabic': f.is_arabic,
            'file_url': f.font_file.url if f.font_file else ''
        } for f in fonts
    ]})


def api_patches(request):
    category = request.GET.get('category')
    patches = PatchLibrary.objects.filter(is_active=True)
    if category:
        patches = patches.filter(category=category)
        
    return JsonResponse({'patches': [
        {
            'id': p.id,
            'name': p.name,
            'category': p.category,
            'image_url': p.image.url
        } for p in patches
    ]})


@require_http_methods(["POST"])
def api_upload_asset(request):
    """رفع صورة تطريز أو شعار مخصص وحفظها في الخادم"""
    if 'file' not in request.FILES:
        return JsonResponse({'success': False, 'error': 'لم يتم إرفاق ملف'}, status=400)

    upload_file = request.FILES['file']
    ext = os.path.splitext(upload_file.name or '')[1].lower()
    if ext not in ALLOWED_UPLOAD_EXTENSIONS:
        return JsonResponse({'success': False, 'error': 'صيغة الملف غير مدعومة (PNG, JPG, WEBP, SVG فقط)'}, status=400)
    if upload_file.size > MAX_UPLOAD_SIZE_BYTES:
        return JsonResponse({'success': False, 'error': 'حجم الملف يتجاوز 5MB'}, status=400)

    upload_type = request.POST.get('type', 'sleeve_patch')
    allowed_types = {choice[0] for choice in CustomUpload.UPLOAD_TYPES}
    if upload_type not in allowed_types:
        upload_type = 'sleeve_patch'

    user = request.user if request.user.is_authenticated else None
    record = CustomUpload.objects.create(
        user=user,
        upload_type=upload_type,
        file=upload_file
    )

    return JsonResponse({
        'success': True,
        'id': record.id,
        'url': record.file.url,
        'name': upload_file.name
    })


@require_http_methods(["GET", "POST"])
def api_drafts(request):
    """جلب مسودات العميل أو حفظ مسودة جديدة"""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'يرجى تسجيل الدخول أولاً'}, status=401)
    if request.method == 'GET':
        drafts = JacketDraft.objects.filter(user=request.user)
        return JsonResponse({'drafts': [
            {
                'id': d.id,
                'name': d.name,
                'config': d.config,
                'updated_at': d.updated_at.strftime('%Y-%m-%d %H:%M')
            } for d in drafts
        ]})
    else:
        try:
            data = json.loads(request.body)
            name = data.get('name', 'تصميم جاكيت جديد').strip()
            config = data.get('config', {})
            draft_id = data.get('draft_id')
            
            if draft_id:
                draft = get_object_or_404(JacketDraft, id=draft_id, user=request.user)
                draft.name = name
                draft.config = config
                draft.save()
            else:
                draft = JacketDraft.objects.create(
                    user=request.user,
                    name=name,
                    config=config
                )
                
            return JsonResponse({
                'success': True,
                'draft_id': draft.id,
                'name': draft.name,
                'message': 'تم حفظ مسودة التصميم في حسابكِ بنجاح'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)


@require_http_methods(["DELETE"])
def api_draft_detail(request, draft_id):
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'يرجى تسجيل الدخول أولاً'}, status=401)
    draft = get_object_or_404(JacketDraft, id=draft_id, user=request.user)
    draft.delete()
    return JsonResponse({'success': True, 'message': 'تم حذف المسودة'})

