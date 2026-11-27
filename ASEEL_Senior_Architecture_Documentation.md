# التوثيق الهندسي الشامل ومعمارية النظام (System Architecture Documentation)
## متجر أسيل للتخرج والجاكيتات المخصصة — ASEEL Senior
**رابط الموقع:** `https://aseel-senior.com/`  
**تاريخ التحليل:** 18 نوفمبر 2026  
**إعداد:** مهندس برمجيات ومحلل نظم (Software Engineer & System Architect)

---

## 1. نظرة عامة ومعمارية النظام (System Architecture Overview)

تم استخراج هذا التوثيق عبر الهندسة العكسية وتحليل حركة الشبكة وسجلات HTTP Archive (ملف `aseel-senior.com.js` بحجم 71.4MB) وحزم الأكواد المصدرية المترجمة (Production Bundles).

### البنية التكنولوجية (Technology Stack):
* **الواجهة الأمامية (Frontend Meta-Framework):**
  * **React 18/19** مع **TanStack Start** (Full-stack SSR Framework يعتمد بروتوكول Framed RPC عبر `/_serverFn/`).
  * **TanStack Router:** توجيه التطبيق من جهة العميل وخادم الـ SSR.
  * **TanStack Query (React Query):** إدارة التخزين المؤقت وتحديث البيانات وإلغاء الصلاحية تلقائياً (`invalidateQueries`).
  * **Tailwind CSS & Framer Motion:** لتصميم واجهات التخصيص ثلاثي الأبعاد والحركات البصرية.
* **البنية التحتية الخلفية (Backend-as-a-Service - BaaS):**
  * **Supabase:** المستضاف على السحابة (`https://xlyzovirszixvejkfeor.supabase.co`).
  * **PostgreSQL & PostgREST:** محرك قاعدة البيانات العلائقية ومولد الـ REST API التلقائي.
  * **Supabase Remote Procedure Calls (RPC):** دوال ومنطق أعمال مدمج على مستوى قاعدة البيانات (Stored Functions).
  * **Supabase Auth:** نظام إدارة الهويات والجلسات (OAuth2 و Email OTP و JWT).
  * **Supabase Storage:** خدمة تخزين الملفات السحابية (مرفوعات التطريز، الخطوط، إيصالات الدفع).
  * **Supabase Realtime:** مزامنة الأسعار والإعدادات فورياً عبر WebSockets و `postgres_changes`.
* **بوابة الدفع (Payment Gateway):**
  * تحويل بنكي محلي (مصرف الراجحي - مؤسسة منيره مداوي الشهراني) مع رفع إيصال التحويل للمراجعة والتدقيق اليدوي من الإدارة، مع بنية تحتية برمجية مهيأة لربط بوابات دفع إلكترونية (`Tap`, `Stripe`).

---

## 2. قائمة بجميع مسارات الـ API المكتشفة (Endpoints List)

### 2.1 مسارات RESTful لقواعد البيانات (Supabase PostgREST)
الرابط الأساسي: `https://xlyzovirszixvejkfeor.supabase.co/rest/v1/`

| المسار (Path) | نوع الطلب (HTTP Method) | الوصف الهندسي والوظيفة | الترويسات الإضافية |
| :--- | :---: | :--- | :--- |
| `/rest/v1/store_products` | `GET` | استعلام كتالوج المنتجات الجاهزة مع إمكانية التصفية بـ `category` أو `featured`. | `Prefer: count=exact` |
| `/rest/v1/product_reviews` | `GET` | جلب تقييمات المنتجات والتعليقات بالاعتماد على `product_slug`. | `Range: 0-4999` |
| `/rest/v1/pricing_config` | `GET` | جلب مصفوفة تسعير الجاكيتات والخدمات الإضافية وتخفيضات الكميات. | `apikey` |
| `/rest/v1/site_settings` | `GET` | جلب إعدادات المتجر العامة (أرقام التواصل والشبكات الاجتماعية). | `apikey` |
| `/rest/v1/jacket_colors` | `GET` | استعلام لوحة الألوان المتاحة لخامات القطن والجلد مع أكواد الـ HEX. | `apikey` |
| `/rest/v1/ribbing_patterns` | `GET` | استعلام أشكال خطوط وتطريز أساور وياقات الجاكيتات. | `apikey` |
| `/rest/v1/jacket_fonts` | `GET` | استعلام الخطوط الطباعية وتطريز الأسماء (العربية والإنجليزية). | `apikey` |
| `/rest/v1/letter_libraries` | `GET` | استرجاع مكتبة باتشات وحروف التطريز الجامعية المعتمدة. | `apikey` |
| `/rest/v1/addresses` | `GET` | استرجاع عناوين الشحن المسجلة للمستخدم الحالي. | `Authorization: Bearer <JWT>` |
| `/rest/v1/addresses` | `POST` | إضافة عنوان شحن وطني جديد للعميل. | `Prefer: return=representation` |
| `/rest/v1/addresses` | `PATCH` | تحديث بيانات عنوان محدد أو تعيينه كعنوان افتراضي. | `Prefer: return=representation` |
| `/rest/v1/addresses` | `DELETE` | حذف عنوان شحن من دفتر العناوين. | `Authorization: Bearer <JWT>` |
| `/rest/v1/jacket_drafts` | `GET` | استعلام مسودات تصاميم الجاكيتات المحفوظة الخاصة بالعميل. | `Authorization: Bearer <JWT>` |
| `/rest/v1/jacket_drafts` | `POST` | حفظ تصميم جديد كمسودة في حساب العميل. | `Prefer: return=representation` |
| `/rest/v1/jacket_drafts` | `PATCH` | تعديل اسم أو تفاصيل تصميم مسودة محفوظة. | `Authorization: Bearer <JWT>` |
| `/rest/v1/jacket_drafts` | `DELETE` | حذف مسودة تصميم من حساب العميل. | `Authorization: Bearer <JWT>` |
| `/rest/v1/jacket_orders` | `GET` | استعلام عناصر السلة (`awaiting_payment`) وسجل الطلبات للمستخدم. | `Authorization: Bearer <JWT>` |
| `/rest/v1/jacket_orders` | `POST` | إنشاء وتثبيت طلب جاكيت جديد (فردي أو جماعي). | `Prefer: return=representation` |
| `/rest/v1/group_orders` | `GET` | استعلام بيانات الطلب الجماعي ورمز الدعوة وحالة الإنجاز. | `Authorization: Bearer <JWT>` |
| `/rest/v1/group_order_jackets` | `GET` | استعلام مقاعد الجاكيتات المحجوزة لأعضاء الدفعة وتفاصيلها. | `Authorization: Bearer <JWT>` |
| `/rest/v1/profiles` | `GET`, `PATCH` | استعلام وتحديث بيانات الملف الشخصي (الاسم، الجوال، الصورة). | `Authorization: Bearer <JWT>` |
| `/rest/v1/staff_accounts` | `GET` | التحقق من وجود صلاحيات إدارية للمستخدم الحالي. | `Authorization: Bearer <JWT>` |

---

### 2.2 مسارات الإجراءات المخزنة (Database RPC Endpoints)
الرابط الأساسي: `https://xlyzovirszixvejkfeor.supabase.co/rest/v1/rpc/`

| اسم الدالة (RPC Name) | نوع الطلب | الوصف الفني | المعاملات الممررة (Parameters) |
| :--- | :---: | :--- | :--- |
| `add_product_to_cart` | `POST` | إضافة منتج قياسي إلى سلة التسوق. | `_product_id`, `_quantity`, `_selections` |
| `delete_cart_order` | `POST` | إزالة طلب/عنصر من السلة. | `_order_id` |
| `submit_payment_receipt` | `POST` | رفع إشعار التحويل البنكي وتحديث حالة الطلب لمراجعة الإدارة. | `_order_id`, `_receipt_path`, `_sender_name` |
| `create_group_order` | `POST` | إنشاء دفعة تخرج جماعية وتوليد كود انضمام (`invite_code`). | `_planned_count`, `_shared_config` |
| `join_group_order` | `POST` | انضمام طالب للدفعة الجماعية باستخدام الرمز. | `_code` |
| `update_group_shared` | `POST` | تحديث التصميم الموحد للدفعة من قبل قائد المجموعة. | `_group_id`, `_shared_config` |
| `upsert_group_slot` | `POST` | تخصيص مقعد الجاكيت الخاص بالعضو (المقاس، الاسم، التطريز). | `_group_id`, `_slot` |
| `leader_upsert_group_slot` | `POST` | تعديل القائد لبيانات مقعد أي عضو في الفريق. | `_group_id`, `_owner_id`, `_slot` |
| `leader_remove_group_slot` | `POST` | استبعاد مقعد عضو من الطلب الجماعي بواسطة القائد. | `_group_id`, `_slot_id` |
| `group_set_planned_count` | `POST` | تعديل العدد المستهدف للدفعة (بين 1 و 50). | `_group_id`, `_count` |
| `delete_group_order` | `POST` | إلغاء وحذف ملف الطلب الجماعي بالكامل. | `_group_id` |
| `submit_group_order` | `POST` | تحويل الطلب الجماعي النهائي إلى السلة مع تطبيق خصومات الشرائح. | `_group_id`, `_config`, `_size`, `_notes`, `_shipping_address`, `_total_price`, `_jacket_count` |
| `customer_update_order` | `POST` | تعديل بيانات الطلب المفتوح بواسطة العميل مع قفل متفائل (Optimistic Lock). | `_order_id`, `_expected_updated_at`, `_config`, `_size`, `_notes`, `_address_id`, `_total_price`, `_jacket_count` |
| `staff_login` | `POST` | تفعيل جلسة صلاحيات الإدارة للموظف المسجل. | بدون معاملات (تعتمد على `auth.uid()`) |

---

### 2.3 مسارات المصادقة وإدارة الهوية (Supabase Auth)
الرابط الأساسي: `https://xlyzovirszixvejkfeor.supabase.co/auth/v1/`

| المسار | نوع الطلب | الوظيفة |
| :--- | :---: | :--- |
| `/auth/v1/user` | `GET` | فحص الـ Claims واسترجاع بيانات الجلسة والمستخدم الحالي. |
| `/auth/v1/token?grant_type=password` | `POST` | تسجيل دخول العميل عبر البريد وكلمة المرور وتوليد التوكن. |
| `/auth/v1/token?grant_type=refresh_token` | `POST` | تجديد Access Token بدون طلب إعادة تسجيل الدخول. |
| `/auth/v1/signup` | `POST` | تسجيل حساب عميل جديد. |
| `/auth/v1/otp` | `POST` | إرسال رمز التحقق لتسجيل الدخول السريع عبر البريد. |
| `/auth/v1/logout` | `POST` | إنهاء الجلسة وإبطال التوكنات على الخادم. |
| `/auth/v1/authorize?provider=google` | `GET` | بدء تدفق تسجيل الدخول بحساب Google OAuth 2.0. |

---

### 2.4 مسارات التخزين السحابي (Supabase Storage)
الرابط الأساسي: `https://xlyzovirszixvejkfeor.supabase.co/storage/v1/`

| المسار | نوع الطلب | الوظيفة |
| :--- | :---: | :--- |
| `/storage/v1/object/sign/jacket-fonts/:file` | `POST` | توليد روابط موقّعة مؤقتة لقراءة وتحميل ملفات الخطوط المحمية. |
| `/storage/v1/object/jacket-uploads/...` | `POST` | رفع صور التطريز والشعارات المخصصة من قبل العميل. |
| `/storage/v1/object/payment-receipts/...` | `POST` | رفع صور إيصالات التحويل البنكي وحفظها في مجلد الطلب. |
| `/storage/v1/object/sign/product-images` | `POST` | توليد روابط Signed URLs لقراءة صور المنتجات لمدة 24 ساعة. |

---

### 2.5 دوال الخادم (TanStack Start RPC Server Functions)
الرابط الأساسي: `https://aseel-senior.com/_serverFn/`

| هاش الدالة (Function Hash) | نوع الطلب | الوظيفة الهندسية |
| :--- | :---: | :--- |
| `8a9fb74153e359016f700b6a30393450fa0ee2177f0f5497573e5c17b62f3820` | `POST` | جلب مناطق ومدن المملكة العربية السعودية للتحقق من عناوين الشحن. |
| `30fa6ae1898cbca0a83615769368fe49f370b33302b89703001df3087ad3d344` | `GET` | تحميل السياسات والشروط المعتمدة للمتجر بصيغة HTML جاهزة. |
| `c8622d4881aac40d6053c7a8b5fee88fc13b0e746b33d275f2eaa05e653c22ef` | `GET` | تجديد روابط الصور والتخزين المجمعة على جهة الخادم. |

---

## 3. هياكل البيانات (Request Payload & Response JSON)

### 3.1 إضافة منتج قياسي إلى السلة (`add_product_to_cart`)
* **Endpoint:** `POST /rest/v1/rpc/add_product_to_cart`
* **Request Payload:**
```json
{
  "_product_id": "graduation-set",
  "_quantity": 1,
  "_selections": {
    "size": "54",
    "color": "black",
    "material": "crepe",
    "notes": "تطريز اسم أروى وسنة 2026 بخط الثلث",
    "fields": {
      "embroidery_name": "أروى جميل",
      "graduation_year": "2026"
    }
  }
}
```
* **Response JSON:**
```json
{
  "order_id": "b3f81e62-c128-48b2-a42e-cf82711d51a9",
  "status": "awaiting_payment"
}
```

---

### 3.2 إرسال طلب جاكيت مخصص (`jacket_orders` Insert)
* **Endpoint:** `POST /rest/v1/jacket_orders`
* **Request Payload:**
```json
{
  "user_id": "c6139cd0-86d0-4720-8353-3c7426832544",
  "jacket_count": 1,
  "size": "M",
  "notes": "يرجى مراعاة مسافة التطريز على الصدر الأيسر",
  "shipping_address": {
    "full_name": "أصيل الصبري",
    "phone": "0594508054",
    "country": "SA",
    "city": "الدمام",
    "district": "الشاطئ",
    "street": "شارع الأمير نايف",
    "national_address": "RMBB2839"
  },
  "total_price": 220,
  "config": {
    "orderType": "individual",
    "materials": {
      "body": "cotton",
      "sleeves": "leather"
    },
    "colors": {
      "body": "#1a1a1a",
      "sleeves": "#f5f5f5",
      "collar": "#1a1a1a",
      "cuffs": "#1a1a1a"
    },
    "ribbingId": "black-white-stripe",
    "back": {
      "name": {
        "text": "ASEEL",
        "font": "Freshman",
        "color": "#f5d6c6",
        "size": 48
      },
      "glitter": true
    },
    "front": {
      "leftChest": {
        "type": "letter",
        "value": "A",
        "color": "#ffffff"
      },
      "rightChest": null
    },
    "sleeves": {
      "right": {
        "top": { "type": "patch", "id": "senior-26" },
        "middle": null,
        "bottom": null
      },
      "left": {
        "top": null,
        "middle": null,
        "bottom": null
      }
    },
    "finishing": {
      "size": "M",
      "innerPrintEnabled": true,
      "innerPrint": "Senior Class 2026",
      "notes": "الرجاء التدقيق على اللون الداكن"
    }
  }
}
```
* **Response JSON:**
```json
{
  "id": "7de89ac1-628b-4a57-897b-fb80dfae169b",
  "order_number": 10428,
  "status": "awaiting_payment",
  "created_at": "2026-11-18T18:45:00.000Z"
}
```

---

### 3.3 رفع إشعار التحويل واعتماد الدفع (`submit_payment_receipt`)
* **Endpoint:** `POST /rest/v1/rpc/submit_payment_receipt`
* **Request Payload:**
```json
{
  "_order_id": "7de89ac1-628b-4a57-897b-fb80dfae169b",
  "_receipt_path": "c6139cd0-86d0-4720-8353-3c7426832544/7de89ac1-628b-4a57-897b-fb80dfae169b/receipt-1731952400.jpg",
  "_sender_name": "أصيل جميل الصبري"
}
```
* **Response JSON:**
```json
{
  "success": true,
  "new_status": "payment_review"
}
```

---

### 3.4 مصفوفة الأسعار الحية من قاعدة البيانات (`pricing_config`)
* **Endpoint:** `GET /rest/v1/pricing_config?select=key,value`
* **Response JSON المسترجع:**
```json
[
  { "key": "base_per_jacket", "value": 190 },
  { "key": "tier_2_6", "value": 190 },
  { "key": "tier_7_14", "value": 180 },
  { "key": "tier_15_29", "value": 170 },
  { "key": "tier_30_60", "value": 165 },
  { "key": "inner_print", "value": 30 },
  { "key": "leather_body", "value": 30 },
  { "key": "glitter_extra", "value": 30 },
  { "key": "member_custom_shared", "value": 20 },
  { "key": "custom_patch_price", "value": 10 },
  { "key": "custom_free_count", "value": 0 },
  { "key": "library_patch_price", "value": 10 },
  { "key": "library_free_count", "value": 3 },
  { "key": "shipping_local", "value": 30 },
  { "key": "shipping_international", "value": 130 }
]
```

---

## 4. آلية المصادقة والحماية (Authentication & Security Headers)

### 4.1 الترويسات الإلزامية (Required Headers)
1. **`apikey` (Supabase Publishable Anon Key):**
   * القيمة المستخرجة: `sb_publishable_J5t7Z8uAhJkhMX0NAjqLDg_hl20r5qr`
   * ترسل مع كل اتصال بالسحابة لتحديد المستأجر وتفعيل جدار الحماية وتحديد معدل الطلبات (Rate Limiting).
2. **`Authorization: Bearer <JWT>`:**
   * رمز الوصول المميز الصادر من Supabase Auth بعد تسجيل الدخول.
   * يحتوي على معرف المستخدم الفريد (`sub: "c6139cd0-86d0-4720-8353-3c7426832544"`) والدور (`role: "authenticated"`).
3. **`Prefer: return=representation`:**
   * تجبر محرك PostgREST على إعادة الكائن الكامل الذي تم إدراجه أو تحديثه بدلاً من إرجاع استجابة فارغة `204 No Content`.

### 4.2 إدارة الجلسات والتخزين
* يتم حفظ الجلسة على المتصفح في الـ `localStorage` بالاسم:
  `sb-xlyzovirszixvejkfeor-auth-token`
* يتم فحص صلاحية التوكن تلقائياً وتجديده باستخدام الـ `refresh_token` في الخلفية قبل انتهاء مهلته.

### 4.3 صلاحيات فريق العمل (Role-Based Access Control - RBAC)
* يمتلك النظام جدولاً مخصصاً باسم `staff_accounts`.
* عند تسجيل الدخول، يُطلق العميل دالة `GET /rest/v1/staff_accounts?select=active,deleted_at&user_id=eq.{id}` ودالة الـ RPC `staff_login`.
* إذا كان الحساب نشطاً (`active: true` و `deleted_at: null`)، تُفتح واجهة الإدارة التي تتيح معاينة جميع الطلبات وتغيير الحالات ومراجعة التحويلات البنكية.

### 4.4 سياسات أمان قاعدة البيانات (Row Level Security - RLS)
* جميع جداول العملاء (`profiles`, `addresses`, `jacket_drafts`, `jacket_orders`) مفعل عليها الـ RLS لمنع أي مستخدم من الوصول لسجلات مستخدم آخر:
  ```sql
  CREATE POLICY "User can only access own records" ON jacket_orders
  FOR ALL USING (auth.uid() = user_id);
  ```
* مجلدات التخزين السحابي (`jacket-fonts` و `payment-receipts`) محمية وتتطلب روابط موقّعة مؤقتة (Signed URLs).

---

## 5. تصميم قاعدة البيانات (Database Schema & ERD)

```mermaid
erDiagram
    PROFILES ||--o{ ADDRESSES : "owns"
    PROFILES ||--o{ JACKET_DRAFTS : "creates"
    PROFILES ||--o{ JACKET_ORDERS : "places"
    PROFILES ||--o{ GROUP_ORDERS : "leads"
    PROFILES ||--o{ GROUP_ORDER_JACKETS : "reserves"
    PROFILES ||--o| STAFF_ACCOUNTS : "may_have"

    STORE_PRODUCTS ||--o{ PRODUCT_REVIEWS : "has"
    GROUP_ORDERS ||--|{ GROUP_ORDER_JACKETS : "contains"
    JACKET_COLORS ||--o{ JACKET_ORDERS : "referenced_in_config"
    RIBBING_PATTERNS ||--o{ JACKET_ORDERS : "referenced_in_config"
    JACKET_FONTS ||--o{ JACKET_ORDERS : "referenced_in_config"

    PROFILES {
        uuid id PK
        string full_name
        string avatar_url
        string phone
        timestamp created_at
        timestamp updated_at
    }

    ADDRESSES {
        uuid id PK
        uuid user_id FK
        string full_name
        string phone
        string country
        string city
        string district
        string street
        string national_address
        boolean is_default
    }

    STORE_PRODUCTS {
        uuid id PK
        string slug UK
        string name
        string category
        text description
        numeric base_price
        jsonb images
        jsonb sections
        boolean published
        boolean featured
        int sort_order
    }

    PRODUCT_REVIEWS {
        uuid id PK
        string product_slug FK
        int rating
        string author_name
        text body
        timestamp created_at
    }

    JACKET_DRAFTS {
        uuid id PK
        uuid user_id FK
        string name
        jsonb config
        timestamp updated_at
    }

    GROUP_ORDERS {
        uuid id PK
        uuid leader_id FK
        string invite_code UK
        int planned_count
        string status
        jsonb shared_config
        timestamp created_at
    }

    GROUP_ORDER_JACKETS {
        uuid id PK
        uuid group_id FK
        uuid owner_id FK
        int position
        boolean is_leader
        boolean placeholder
        jsonb slot_data
    }

    JACKET_ORDERS {
        uuid id PK
        bigint order_number
        uuid user_id FK
        string status
        string size
        int jacket_count
        numeric total_price
        numeric total_override
        string payment_receipt_path
        jsonb config
        jsonb shipping_address
        timestamp created_at
        timestamp updated_at
    }

    PRICING_CONFIG {
        string key PK
        numeric value
    }

    SITE_SETTINGS {
        string key PK
        string value
    }

    STAFF_ACCOUNTS {
        uuid id PK
        uuid user_id FK
        boolean active
        timestamp deleted_at
    }
```

### حقول الجداول الأساسية المكتشفة:

1. **جدول `profiles`:**  
   `id` (PK, UUID), `full_name` (Text), `avatar_url` (Text), `phone` (Text), `created_at` (Timestamp), `updated_at` (Timestamp).
2. **جدول `addresses`:**  
   `id` (PK, UUID), `user_id` (FK, UUID), `full_name` (Text), `phone` (Text), `phone_country` (Text), `phone_verified` (Boolean), `country` (Text), `city` (Text), `district` (Text), `street` (Text), `details` (Text), `national_address` (Text), `latitude` (Float), `longitude` (Float), `is_default` (Boolean).
3. **جدول `store_products`:**  
   `id` (PK, UUID), `slug` (Unique, Text), `name` (Text), `category` (Text), `description` (Text), `base_price` (Numeric), `images` (JSONB), `sections` (JSONB), `published` (Boolean), `featured` (Boolean), `sort_order` (Integer).
4. **جدول `product_reviews`:**  
   `id` (PK, UUID), `product_slug` (FK, Text), `rating` (Integer), `author_name` (Text), `body` (Text), `created_at` (Timestamp).
5. **جدول `jacket_orders`:**  
   `id` (PK, UUID), `order_number` (BigInt), `user_id` (FK, UUID), `status` (Text), `size` (Text), `jacket_count` (Integer), `notes` (Text), `shipping_address` (JSONB), `total_price` (Numeric), `total_override` (Numeric), `paid_in_full` (Boolean), `remaining_amount` (Numeric), `payment_receipt_path` (Text), `config` (JSONB), `created_at` (Timestamp), `updated_at` (Timestamp).
6. **جدول `group_orders`:**  
   `id` (PK, UUID), `leader_id` (FK, UUID), `invite_code` (Unique, Text), `planned_count` (Integer), `status` (Text), `shared_config` (JSONB), `created_at` (Timestamp).
7. **جدول `group_order_jackets`:**  
   `id` (PK, UUID), `group_id` (FK, UUID), `owner_id` (FK, UUID), `is_leader` (Boolean), `position` (Integer), `placeholder` (Boolean), `slot_data` (JSONB).
8. **جدول `pricing_config`:**  
   `key` (PK, Text), `value` (Numeric).
9. **جدول `site_settings`:**  
   `key` (PK, Text), `value` (Text).

---

## 6. تسلسل العمليات خطوة بخطوة (System Workflows)

### 6.1 تخصيص الجاكيت والحساب الفوري للتكلفة
```mermaid
sequenceDiagram
    autonumber
    actor Customer as العميل
    participant Customizer as محرك التخصيص (React)
    participant Storage as تخزين الخطوط والشعارات
    participant DB as قاعدة البيانات (Supabase)

    Customer->>Customizer: فتح مسار /customize
    Customizer->>DB: استعلام jacket_colors, ribbing_patterns, jacket_fonts
    Customizer->>DB: استعلام pricing_config
    Customizer->>Storage: طلب Signed URLs لملفات الخطوط
    Customizer->>DB: الاشتراك بقناة Realtime (pricing_config_changes)
    Customer->>Customizer: تعديل الألوان وإضافة طباعة وتطريز لامع
    Customizer->>Customizer: إعادة حساب السعر تلقائياً وفق معادلة التسعير
    Customer->>Customizer: النقر على "حفظ التصميم"
    Customizer->>DB: POST /rest/v1/jacket_drafts
```

---

### 6.2 دورة حياة الطلبات الجماعية (Graduation Group Workflow)
1. **بدء الطلب:** ينشئ قائد الدفعة المجموعة عبر دالة `create_group_order` ويثبت الخيارات المشتركة (لون الجاكيت، تطريز الظهر الموحد لسنة التخرج).
2. **رمز الدعوة:** يُصدر النظام رمزاً فريداً (`invite_code`) يشاركه القائد مع زملائه في الدفعة.
3. **انضمام الأعضاء:** يدخل الزملاء الرمز للانضمام عبر `join_group_order`، ويقوم كل طالب بتخصيص مقعده (`upsert_group_slot`) بتحديد مقاسه واسم التخرج وتطريز أكمامه.
4. **تطبيق الخصم الجماعي:** يطبق محرك الأسعار الخصم تلقائياً حسب عدد المقاعد المحجوزة (مثال: 15-29 جاكيت بسعر 170 ريال للقطعة بدلاً من 190 ريال).
5. **الاعتماد النهائي:** يعتمد القائد الطلب، فيتم استدعاء `submit_group_order` ونقل كافة الجاكيتات إلى طلب مجمع بجدول `jacket_orders`.

---

### 6.3 دورة الدفع واعتماد التحويل البنكي
```mermaid
sequenceDiagram
    autonumber
    actor Customer as العميل
    participant Cart as سلة المشتريات
    participant Storage as تخزين Supabase
    participant DB as قاعدة Supabase
    actor Staff as مشرف المتجر

    Customer->>Cart: استعراض السلة وإتمام الطلب
    Cart->>Cart: فتح نافذة الدفع PaymentDialog وعرض آيبان الراجحي
    Customer->>Cart: إدخال اسم صاحب الحساب ورفع إشعار التحويل
    Cart->>Storage: رفع صورة الإيصال لمجلد payment-receipts
    Cart->>DB: استدعاء RPC submit_payment_receipt
    DB-->>Cart: نقل حالة الطلب إلى payment_review
    Staff->>DB: استعراض الطلب عبر واجهة الإدارة
    Staff->>Storage: تدقيق ومطابقة صورة الإيصال البنكي
    Staff->>DB: تحويل الطلب إلى reviewing ثم designing للتنفيذ
```

---

### 6.4 آلة الحالات الكاملة لتنفيذ الطلبات (16 حالة تشغيلية)

```mermaid
flowchart TD
    awaiting_payment["في انتظار الدفع (awaiting_payment)"] -->|رفع إيصال الحوالة| payment_review["مراجعة الدفع (payment_review)"]
    payment_review -->|تأكيد الحوالة| reviewing["بانتظار المراجعة (reviewing)"]
    reviewing -->|اعتماد التفاصيل| designing["قيد التصميم (designing)"]
    designing --> awaiting_assignment["بانتظار الإسناد للتنفيذ (awaiting_assignment)"]
    awaiting_assignment --> producing["قيد التنفيذ والتطريز (producing)"]
    producing -.->|طلب تعديل| awaiting_revision["بانتظار التعديل (awaiting_revision)"]
    awaiting_revision -.-> producing
    producing --> prepared["تم التجهيز (prepared)"]
    prepared --> awaiting_packaging["بانتظار التغليف (awaiting_packaging)"]
    awaiting_packaging --> shipping_in_progress["قيد الشحن (shipping_in_progress)"]
    shipping_in_progress --> awaiting_shipping["في الطريق (awaiting_shipping)"]
    awaiting_shipping --> shipped["تم الشحن (shipped)"]
    shipped --> completed["تم التسليم (completed)"]

    reviewing -.->|إلغاء| cancelled["طلب ملغي (cancelled)"]
    completed -.->|استرجاع| returned["طلب مسترجع (returned)"]
```
