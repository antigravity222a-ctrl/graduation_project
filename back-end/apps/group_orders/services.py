from decimal import Decimal
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from .models import GroupOrder, GroupOrderSlot
from apps.customizer.services import PricingEngine

class GroupOrderService:
    """
    منطق أعمال إدارة دفعات التخرج الجماعية
    Graduation Group Orders Workflow Engine
    """

    @classmethod
    def create_group(cls, leader, title: str, planned_count: int, shared_config: dict, allow_custom_shared: bool = False) -> GroupOrder:
        """إنشاء دفعة جديدة وتثبيت مقعد القائد"""
        count = max(1, min(100, int(planned_count)))
        group = GroupOrder.objects.create(
            leader=leader,
            title=title.strip() or f"دفعة تخرج {leader.get_full_name() or leader.username}",
            planned_count=count,
            shared_config=shared_config,
            allow_member_custom_shared=allow_custom_shared
        )

        # إنشاء مقعد القائد تلقائياً برقم 1
        GroupOrderSlot.objects.create(
            group=group,
            user=leader,
            student_name=leader.get_full_name() or leader.username,
            student_phone=getattr(leader.profile, 'phone', ''),
            size=shared_config.get('finishing', {}).get('size', 'M'),
            position=1,
            is_leader=True,
            is_confirmed=True,
            slot_config=shared_config
        )
        return group

    @classmethod
    def join_group(cls, invite_code: str, student_name: str, student_phone: str = '', user=None) -> GroupOrderSlot:
        """انضمام طالب للدفعة الجماعية باستخدام الرمز"""
        code = invite_code.strip().upper()
        group = GroupOrder.objects.filter(invite_code=code, status='open').first()
        if not group:
            raise ValidationError("رمز الانضمام غير صحيح، أو تم إقفال الدفعة من قبل القائد.")

        # التحقق مما إذا كان الطالب منضم مسبقاً
        existing_slot = None
        if user and user.is_authenticated:
            existing_slot = group.slots.filter(user=user).first()
        elif student_phone:
            existing_slot = group.slots.filter(student_phone=student_phone).first()

        if existing_slot:
            return existing_slot

        # تخصيص موضع المقعد التالي
        next_pos = group.slots.count() + 1
        slot = GroupOrderSlot.objects.create(
            group=group,
            user=user if (user and user.is_authenticated) else None,
            student_name=student_name.strip() or f"طالب #{next_pos}",
            student_phone=student_phone.strip(),
            size='M',
            position=next_pos,
            is_leader=False,
            is_confirmed=False,
            slot_config=group.shared_config
        )
        return slot

    @classmethod
    def update_slot(cls, slot: GroupOrderSlot, size: str, student_name: str, student_name_on_back: str, patches: list = None, notes: str = '') -> GroupOrderSlot:
        """تحديث بيانات المقعد الشخصي للطالب"""
        if slot.group.is_locked:
            raise ValidationError("لا يمكن تعديل المقعد، تم إقفال المجموعة للمراجعة النهائية.")

        slot.size = size
        slot.student_name = student_name.strip()
        
        # دمج التخصيص في config المقعد
        cfg = dict(slot.slot_config or slot.group.shared_config)
        cfg.setdefault('back', {})
        cfg['back'].setdefault('name', {})
        cfg['back']['name']['text'] = student_name_on_back.strip()[:30]
        
        cfg.setdefault('finishing', {})
        cfg['finishing']['size'] = size
        cfg['finishing']['notes'] = notes.strip()

        if patches:
            cfg.setdefault('sleeves', {})
            # تحديث باتشات الأكمام الخاصة بالطالب
            pass

        slot.slot_config = cfg
        slot.is_confirmed = True
        slot.save()
        return slot

    @classmethod
    def calculate_group_summary(cls, group: GroupOrder) -> dict:
        """حساب إجمالي وتفاصيل تكلفة الدفعة مع تطبيق الخصومات"""
        slots = list(group.slots.all())
        slots_data = [{
            'id': s.id,
            'student_name': s.student_name,
            'size': s.size,
            'config': s.slot_config or group.shared_config
        } for s in slots]

        result = PricingEngine.calculate_group_order(
            shared_config=group.shared_config,
            member_slots=slots_data
        )
        base_single = PricingEngine.get_tier_base_price(1)
        completed_slots = sum(1 for s in slots if s.is_confirmed)
        planned = max(1, group.planned_count or 1)
        target_progress = min(100, int((len(slots) / planned) * 100))
        unit_price = result['tier_base_price']
        result.update({
            'total_members': result['member_count'],
            'completed_slots': completed_slots,
            'target_progress': target_progress,
            'unit_price': unit_price,
            'unit_savings': max(Decimal('0.00'), base_single - unit_price),
            'total_cost': result['grand_total'],
        })
        return result

    @classmethod
    def toggle_lock(cls, group: GroupOrder) -> GroupOrder:
        """إقفال أو إعادة فتح استقبال الأعضاء في الدفعة"""
        if group.status == 'open':
            group.status = 'locked'
        elif group.status == 'locked':
            group.status = 'open'
        group.save()
        return group

    @classmethod
    def convert_to_cart(cls, group: GroupOrder, cart):
        """تحويل طلب الدفعة بالكامل إلى عنصر في سلة المشتريات"""
        from apps.orders.models import CartItem
        summary = cls.calculate_group_summary(group)
        item = CartItem.objects.create(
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
        return item


