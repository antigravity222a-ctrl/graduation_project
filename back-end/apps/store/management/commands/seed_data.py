from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apps.store.models import Category, Product
from apps.customizer.models import PricingConfig, JacketColor, RibbingPattern, JacketFont, PatchLibrary

class Command(BaseCommand):
    help = 'Seeds initial store categories, products, jacket customizer colors, fonts, patches, and pricing matrix.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE('بدء تجهيز البيانات الأولية لمتجر أسيل لمنتجات التخرج...'))

        # 1. Superuser
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser('admin', 'admin@aseel-senior.com', 'admin123456')
            admin_user.first_name = 'مدير'
            admin_user.last_name = 'النظام'
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('تم إنشاء حساب المشرف العام: admin / admin123456'))

        # 2. Pricing Config
        pricing_items = [
            ('base_per_jacket', Decimal('190.00'), 'سعر الجاكيت الأساسي للقطعة الفردية'),
            ('tier_2_6', Decimal('190.00'), 'شريحة 1 - 6 قطع'),
            ('tier_7_14', Decimal('180.00'), 'شريحة 7 - 14 قطعة'),
            ('tier_15_29', Decimal('170.00'), 'شريحة 15 - 29 قطعة'),
            ('tier_30_60', Decimal('165.00'), 'شريحة 30 فأكثر للطلبات الجماعية'),
            ('leather_body', Decimal('30.00'), 'إضافة خامة الجلد لجسم الجاكيت'),
            ('inner_print', Decimal('30.00'), 'طباعة البطانة الداخلية'),
            ('glitter_extra', Decimal('30.00'), 'تطريز بخيوط الجليتر اللامعة'),
            ('library_free_count', Decimal('3'), 'عدد الرقع المجانية لكل جاكيت'),
            ('library_patch_price', Decimal('10.00'), 'سعر الرقعة الإضافية من المكتبة'),
            ('custom_patch_price', Decimal('10.00'), 'سعر رفع الشعار المخصص الإضافي'),
            ('member_custom_shared', Decimal('20.00'), 'تخصيص رقعة فردية في طلب الدفعة'),
            ('shipping_local', Decimal('30.00'), 'تكلفة الشحن المحلي القياسي'),
        ]
        for key, val, desc in pricing_items:
            PricingConfig.objects.update_or_create(
                key=key,
                defaults={'value': val, 'description': desc}
            )
        self.stdout.write(self.style.SUCCESS('تم إعداد مصفوفة الأسعار وخصومات الكميات (PricingConfig)'))

        # 3. Jacket Colors
        colors_data = [
            ('أسود كلاسيكي', '#1a1a1a', 'cotton', 1),
            ('خمري ملكي', '#5a1530', 'cotton', 2),
            ('أوف وايت كريمي', '#f5f5f5', 'cotton', 3),
            ('كحلي داكن', '#10223e', 'cotton', 4),
            ('أخضر غامق', '#1b3b2b', 'cotton', 5),
            ('وردي ناعم', '#e8a5a5', 'cotton', 6),
            ('أسود جلد فاخر', '#1a1a1a', 'leather', 7),
            ('أوف وايت جلد فاخر', '#f5f5f5', 'leather', 8),
            ('خمري جلد فاخر', '#5a1530', 'leather', 9),
            ('كحلي جلد فاخر', '#10223e', 'leather', 10),
        ]
        for name, hex_code, mat, order in colors_data:
            JacketColor.objects.get_or_create(
                name=name,
                material=mat,
                defaults={'hex': hex_code, 'sort_order': order, 'is_active': True}
            )
        self.stdout.write(self.style.SUCCESS(f'تم إدراج {len(colors_data)} ألوان معتمدة للجاكيت'))

        # 4. Ribbing Patterns
        ribbings_data = [
            ('خمري مع خطوط بيضاء', '#5a1530', '#5a1530', '#ffffff'),
            ('أسود مع خطوط بيضاء', '#1a1a1a', '#1a1a1a', '#ffffff'),
            ('كحلي مع خطوط كريمية', '#10223e', '#10223e', '#f5f5f5'),
            ('خمري سادة', '#5a1530', '#5a1530', '#5a1530'),
            ('أسود سادة', '#1a1a1a', '#1a1a1a', '#1a1a1a'),
        ]
        for name, collar, cuffs, accent in ribbings_data:
            RibbingPattern.objects.get_or_create(
                name=name,
                defaults={
                    'collar_hex': collar,
                    'cuffs_hex': cuffs,
                    'accent_hex': accent,
                    'is_active': True
                }
            )
        self.stdout.write(self.style.SUCCESS(f'تم إدراج {len(ribbings_data)} أنماط ياقة وأطراف مضلعة'))

        # 5. Fonts
        fonts_data = [
            ('خط تجوال العربي', 'Tajawal', True),
            ('خط الخط العربي الحديث (IBM Plex)', 'IBM Plex Sans Arabic', True),
            ('خط الثلث الكلاسيكي', 'Amiri', True),
            ('Playfair Varsity English', 'Playfair Display', False),
        ]
        for name, family, is_ar in fonts_data:
            JacketFont.objects.get_or_create(
                font_family=family,
                defaults={'name': name, 'is_arabic': is_ar, 'is_active': True}
            )
        self.stdout.write(self.style.SUCCESS(f'تم إدراج {len(fonts_data)} خطوط تطريز'))

        # 6. Categories
        categories_data = [
            ('طقم التخرج', 'graduation-set', 'أطقم التخرج الفاخرة تشمل الروب والوشاح والقبعة المطرزة بالاسم', 1),
            ('جاكيت السينيور', 'jacket', 'جاكيتات التخرج المصنوعة من أفخر خامات الصوف والجلد مع إمكانية التخصيص الكامل', 2),
            ('هودي السينيور', 'hoodie', 'هوديز التخرج العصرية المريحة للطلبات الفردية والجماعية', 3),
            ('القبعة والوشاح', 'caps-sashes', 'أوشحة وقبعات التخرج الملكية المنسوجة والمطرزة بأعلى دقة', 4),
            ('البروشات', 'brooches', 'بروشات التخرج المذهبة والفضية المنقوشة بالاسم وسنة التخرج', 5),
        ]
        cat_objs = {}
        for name, slug, desc, order in categories_data:
            cat, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'description': desc, 'sort_order': order, 'is_active': True}
            )
            cat_objs[slug] = cat
        self.stdout.write(self.style.SUCCESS(f'تم إدراج {len(categories_data)} أقسام رئيسية'))

        # 7. Products
        products_data = [
            (
                'جاكيت التخرج المخصص (سينيور)',
                'senior-jacket',
                cat_objs['jacket'],
                Decimal('190.00'),
                'جاكيت التخرج الأيقوني (Varsity Jacket) من أسيل. يمكنكِ اختيار الخامات والألوان والتطريزات الخاصة بكِ عبر مصممنا التفاعلي أو الانضمام لدفعتكِ.',
                True, True, 1
            ),
            (
                'طقم تخرج ملكي متكامل',
                'royal-graduation-set',
                cat_objs['graduation-set'],
                Decimal('320.00'),
                'طقم تخرج كامل ومتقن يضم عباية التخرج المصممة بقصة ملكية انسيابية، مع وشاح مطرز باسمكِ وسنة التخرج وقبعة كلاسيكية مع شرابة حريرية.',
                False, True, 2
            ),
            (
                'هودي التخرج بتطريز الاسم',
                'senior-hoodie',
                cat_objs['hoodie'],
                Decimal('150.00'),
                'هودي سينيور ناعم ودافئ مصنوع من القطن العالي الجودة، مطرز بعبارة السينيور والاسم وسنة 2026.',
                False, True, 3
            ),
            (
                'قبعة ووشاح التخرج الفاخر',
                'cap-and-sash',
                cat_objs['caps-sashes'],
                Decimal('95.00'),
                'وشاح تخرج قماشي فاخر مع قبعة متناسقة، متوفر بعدة ألوان ملكية مع تطريز الاسم بخيوط برّاقة.',
                False, True, 4
            ),
            (
                'بروش التخرج بالاسم مذهب',
                'custom-brooch',
                cat_objs['brooches'],
                Decimal('45.00'),
                'بروش معدني فاخر مطلي بالذهب عيار 18 أو الفضة، محفور بالاسم وسنة التخرج ومغلف في علبة إهداء أنيقة.',
                False, True, 5
            ),
        ]
        for name, slug, cat, price, desc, custom, feat, order in products_data:
            Product.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'category': cat,
                    'base_price': price,
                    'description': desc,
                    'is_customizable': custom,
                    'is_featured': feat,
                    'is_published': True,
                    'sort_order': order,
                }
            )
        self.stdout.write(self.style.SUCCESS(f'تم إدراج {len(products_data)} منتجات رئيسية في المتجر'))

        self.stdout.write(self.style.SUCCESS('✨ اكتملت زراعة كافة البيانات الأولية للمشروع بنجاح!'))
