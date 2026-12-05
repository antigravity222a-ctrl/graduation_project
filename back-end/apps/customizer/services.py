from decimal import Decimal
from .models import PricingConfig

class PricingEngine:
    """
    محرك احتساب أسعار الجاكيتات المخصصة وخصومات الكميات
    Server-side Re-verification & Dynamic Pricing Calculator
    """
    DEFAULT_CONFIG = {
        'base_per_jacket': Decimal('190.00'),
        'tier_2_6': Decimal('190.00'),
        'tier_7_14': Decimal('180.00'),
        'tier_15_29': Decimal('170.00'),
        'tier_30_60': Decimal('165.00'),
        'leather_body': Decimal('0.00'),
        'inner_print': Decimal('30.00'),
        'glitter_extra': Decimal('30.00'),
        'library_free_count': Decimal('3'),
        'library_patch_price': Decimal('10.00'),
        'custom_patch_price': Decimal('10.00'),
        'member_custom_shared': Decimal('20.00'),
        'shipping_local': Decimal('30.00'),
    }

    @classmethod
    def get_pricing_matrix(cls):
        """قراءة مصفوفة الأسعار من قاعدة البيانات مع قيم افتراضية آمنة"""
        matrix = cls.DEFAULT_CONFIG.copy()
        for item in PricingConfig.objects.all():
            matrix[item.key] = item.value
        return matrix

    @classmethod
    def get_tier_base_price(cls, quantity: int, matrix=None) -> Decimal:
        """تحديد سعر القطعة الأساسي وفق شريحة عدد الجاكيتات المطلوبة"""
        if matrix is None:
            matrix = cls.get_pricing_matrix()
            
        qty = max(1, quantity)
        if qty >= 30:
            return matrix.get('tier_30_60', cls.DEFAULT_CONFIG['tier_30_60'])
        elif qty >= 15:
            return matrix.get('tier_15_29', cls.DEFAULT_CONFIG['tier_15_29'])
        elif qty >= 7:
            return matrix.get('tier_7_14', cls.DEFAULT_CONFIG['tier_7_14'])
        else:
            return matrix.get('base_per_jacket', cls.DEFAULT_CONFIG['base_per_jacket'])

    @classmethod
    def calculate_single_jacket(cls, config: dict, quantity: int = 1, is_group_member: bool = False, matrix=None) -> dict:
        """
        حساب تكلفة الجاكيت الواحد بدقة وتفصيل البنود الإضافية
        """
        if matrix is None:
            matrix = cls.get_pricing_matrix()

        base_unit_price = cls.get_tier_base_price(quantity, matrix)
        addons = []
        addons_total = Decimal('0.00')

        # 1. فحص خامة الجسم (الجلد مجاني افتراضياً)
        materials = config.get('materials', {})
        if materials.get('body') == 'leather':
            cost = matrix.get('leather_body', Decimal('0.00'))
            if cost > 0:
                addons.append({'name': 'خامة الجسم من الجلد الفاخر', 'price': cost})
                addons_total += cost

        # 2. فحص الطباعة الداخلية على البطانة (+30 ريال)
        finishing = config.get('finishing', {})
        if finishing.get('innerPrintEnabled') or finishing.get('innerPrint'):
            cost = matrix.get('inner_print', Decimal('30.00'))
            addons.append({'name': 'طباعة بطانة داخلية تذكارية', 'price': cost})
            addons_total += cost

        # 3. فحص التطريز اللامع الفاخر (Glitter = +30 ريال)
        back = config.get('back', {})
        if back.get('glitter') is True:
            cost = matrix.get('glitter_extra', Decimal('30.00'))
            addons.append({'name': 'تطريز خيوط لامعة (Glitter Finish)', 'price': cost})
            addons_total += cost

        # 4. حساب عدد الباتشات والشعارات المضافة (3 مجاناً وما زاد بـ 10 ر.س)
        patch_count = 0
        
        # باتشات الأكمام
        sleeves = config.get('sleeves', {})
        for side in ['right', 'left']:
            side_data = sleeves.get(side, {})
            if isinstance(side_data, dict):
                for zone in ['top', 'middle', 'bottom']:
                    if side_data.get(zone):
                        patch_count += 1

        # شعارات الصدر
        front = config.get('front', {})
        if front.get('leftChest'):
            patch_count += 1
        if front.get('rightChest'):
            patch_count += 1

        free_limit = int(matrix.get('library_free_count', 3))
        extra_patches = max(0, patch_count - free_limit)
        if extra_patches > 0:
            patch_unit_price = matrix.get('library_patch_price', Decimal('10.00'))
            patches_cost = Decimal(extra_patches) * patch_unit_price
            addons.append({
                'name': f'باتشات وشعارات إضافية ({extra_patches} قطع بعد الحد المجاني)',
                'price': patches_cost
            })
            addons_total += patches_cost

        # 5. خيار تعديل التصميم المشترك في المجموعات (+20 ريال)
        if is_group_member and config.get('customShared'):
            cost = matrix.get('member_custom_shared', Decimal('20.00'))
            addons.append({'name': 'تخصيص فردي مغاير لتصميم الدفعة المشترك', 'price': cost})
            addons_total += cost

        final_single_price = base_unit_price + addons_total

        return {
            'base_unit_price': base_unit_price,
            'addons': addons,
            'addons_total': addons_total,
            'final_single_price': final_single_price,
            'patch_count': patch_count,
            'extra_patches_count': extra_patches,
            'applied_tier_qty': quantity,
        }

    @classmethod
    def calculate_group_order(cls, shared_config: dict, member_slots: list, matrix=None) -> dict:
        """
        احتساب تكلفة دفعة تخرج كاملة مع تطبيق خصم الشريحة على كل الأعضاء
        """
        if matrix is None:
            matrix = cls.get_pricing_matrix()

        total_members = max(1, len(member_slots))
        tier_price = cls.get_tier_base_price(total_members, matrix)

        slots_detailed = []
        grand_total = Decimal('0.00')

        for slot in member_slots:
            slot_config = slot.get('config', shared_config)
            calc = cls.calculate_single_jacket(
                config=slot_config,
                quantity=total_members,
                is_group_member=True,
                matrix=matrix
            )
            slots_detailed.append({
                'slot_id': slot.get('id'),
                'student_name': slot.get('student_name', 'طالب'),
                'size': slot.get('size', 'M'),
                'price': calc['final_single_price'],
                'addons': calc['addons'],
            })
            grand_total += calc['final_single_price']

        return {
            'member_count': total_members,
            'tier_base_price': tier_price,
            'slots': slots_detailed,
            'grand_total': grand_total,
        }

