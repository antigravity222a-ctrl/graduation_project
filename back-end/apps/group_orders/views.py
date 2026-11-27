from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import json

from .models import GroupOrder, GroupOrderSlot
from .services import GroupOrderService
from apps.orders.models import Cart, CartItem

@login_required
def create_group_view(request):
    """إنشاء طلب دفعة جماعية جديد"""
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        planned_count = int(request.POST.get('planned_count', 15))
        shared_config_raw = request.POST.get('shared_config')
        
        shared_config = {}
        if shared_config_raw:
            try:
                shared_config = json.loads(shared_config_raw)
            except Exception:
                pass
        
        # إعداد قيم افتراضية للتصميم المشترك إذا لم ترسل
        if not shared_config:
            shared_config = {
                'orderType': 'group',
                'materials': {'body': 'cotton', 'sleeves': 'leather'},
                'colors': {'body': '#1a1a1a', 'sleeves': '#f5f5f5', 'collar': '#1a1a1a', 'cuffs': '#1a1a1a'},
                'back': {'name': {'text': '', 'font': 'Tajawal', 'color': '#f5d6c6', 'size': 48}},
                'finishing': {'size': 'M'}
            }
            
        group = GroupOrderService.create_group(
            leader=request.user,
            title=title,
            planned_count=planned_count,
            shared_config=shared_config
        )
        messages.success(request, f'تم إنشاء مجموعة الدفعة بنجاح! رمز الانضمام هو: {group.invite_code}')
        return redirect('group_orders:dashboard', group_id=group.id)
        
    return render(request, 'group_orders/create.html')


def join_group_view(request):
    """انضمام طالب لمجموعة التخرج عبر رمز الدعوة"""
    if request.method == 'POST':
        code = request.POST.get('invite_code', '').strip().upper()
        student_name = request.POST.get('student_name', '').strip()
        student_phone = request.POST.get('student_phone', '').strip()
        
        try:
            slot = GroupOrderService.join_group(
                invite_code=code,
                user=request.user,
                student_name=student_name,
                student_phone=student_phone
            )
            messages.success(request, f'أهلاً بكِ في {slot.group.title}! يمكنكِ الآن تحديد مقاسكِ واسمكِ.')
            return redirect('group_orders:slot_customize', slot_id=slot.id)
        except Exception as e:
            messages.error(request, str(e))
            
    code_from_url = request.GET.get('code', '')
    return render(request, 'group_orders/join.html', {'code_from_url': code_from_url})


@login_required
def dashboard_view(request, group_id):
    """لوحة تحكم قائد الدفعة"""
    group = get_object_or_404(GroupOrder, id=group_id, leader=request.user)
    pricing_summary = GroupOrderService.calculate_group_summary(group)
    
    return render(request, 'group_orders/dashboard.html', {
        'group': group,
        'slots': group.slots.all(),
        'pricing_summary': pricing_summary,
    })


def slot_customize_view(request, slot_id):
    """تخصيص مقعد الطالب (المقاس واسم التطريز على الظهر)"""
    slot = get_object_or_404(GroupOrderSlot, id=slot_id)
    
    if request.method == 'POST':
        size = request.POST.get('size', 'M')
        student_name = request.POST.get('student_name', slot.student_name)
        name_on_back = request.POST.get('name_on_back', '')
        notes = request.POST.get('notes', '')
        
        try:
            GroupOrderService.update_slot(
                slot=slot,
                size=size,
                student_name=student_name,
                student_name_on_back=name_on_back,
                notes=notes
            )
            messages.success(request, 'تم حفظ وتأكيد مقاسكِ واسمكِ بنجاح!')
            if slot.is_leader:
                return redirect('group_orders:dashboard', group_id=slot.group.id)
            return render(request, 'group_orders/slot_confirmed.html', {'slot': slot})
        except Exception as e:
            messages.error(request, str(e))
            
    return render(request, 'group_orders/slot_customize.html', {
        'slot': slot,
        'group': slot.group,
    })


@login_required
@require_http_methods(["POST"])
def remove_slot_view(request, slot_id):
    """استبعاد مقعد من قبل قائد الدفعة"""
    slot = get_object_or_404(GroupOrderSlot, id=slot_id)
    if slot.group.leader != request.user:
        messages.error(request, 'لا تملكين صلاحية استبعاد هذا المقعد.')
        return redirect('store:index')
        
    group_id = slot.group.id
    if slot.is_leader:
        messages.error(request, 'لا يمكن حذف مقعد قائد الدفعة.')
    else:
        slot.delete()
        messages.success(request, 'تم استبعاد المقعد من الدفعة.')
        
    return redirect('group_orders:dashboard', group_id=group_id)


@login_required
@require_http_methods(["POST"])
def toggle_lock_view(request, group_id):
    """إقفال / فتح المجموعة للمراجعة والتعديل"""
    group = get_object_or_404(GroupOrder, id=group_id, leader=request.user)
    if group.status == 'open':
        group.status = 'locked'
        messages.info(request, 'تم إقفال استقبال التعديلات للمراجعة النهائية.')
    elif group.status == 'locked':
        group.status = 'open'
        messages.info(request, 'تمت إعادة فتح المجموعة لاستقبال الأعضاء.')
    group.save()
    return redirect('group_orders:dashboard', group_id=group.id)


@login_required
@require_http_methods(["POST"])
def convert_to_cart_view(request, group_id):
    """تحويل طلب الدفعة الجماعية بالكامل إلى السلة تمهيداً للدفع"""
    group = get_object_or_404(GroupOrder, id=group_id, leader=request.user)
    
    # حساب السعر النهائي وتطبيق الخصم
    summary = GroupOrderService.calculate_group_summary(group)
    
    # الحصول على السلة
    session_key = request.session.session_key
    if not session_key:
        request.session.save()
        session_key = request.session.session_key
        
    cart, _ = Cart.objects.get_or_create(user=request.user, session_key=session_key)
    
    # إضافة عنصر الطلب الجماعي
    CartItem.objects.create(
        cart=cart,
        item_type='group_order',
        group_order=group,
        custom_config=group.shared_config,
        quantity=summary['member_count'],
        unit_price=summary['tier_base_price'],
        total_price=summary['grand_total'],
        selections={'summary': f"دفعة تخرج: {group.title} ({summary['member_count']} جاكيت)"}
    )
    
    group.status = 'converted'
    group.save()
    
    messages.success(request, f'تم تحويل طلب الدفعة ({summary["member_count"]} جاكيت) إلى سلة المشتريات مع تطبيق خصم الكميات!')
    return redirect('orders:cart')

