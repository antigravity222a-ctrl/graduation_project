import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q, Avg
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import Category, Product, ProductReview, CustomerSuggestion, GalleryItem

def index_view(request):
    categories = Category.objects.filter(is_active=True).order_by('sort_order')
    featured_products = Product.objects.filter(is_published=True, is_featured=True).order_by('sort_order')[:10]
    all_products = Product.objects.filter(is_published=True).order_by('sort_order')
    
    return render(request, 'store/index.html', {
        'categories': categories,
        'featured_products': featured_products,
        'all_products': all_products,
    })


def shop_view(request):
    category_slug = request.GET.get('category')
    search_query = request.GET.get('q', '').strip()
    categories = Category.objects.filter(is_active=True)
    products = Product.objects.filter(is_published=True)

    current_category = None
    if category_slug:
        current_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=current_category)

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    return render(request, 'store/shop.html', {
        'products': products,
        'categories': categories,
        'current_category': current_category,
        'search_query': search_query,
    })


def category_detail_view(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = Product.objects.filter(category=category, is_published=True).order_by('sort_order')
    return render(request, 'store/category.html', {
        'category': category,
        'products': products,
    })


def product_detail_view(request, slug):
    product = get_object_or_404(Product, slug=slug, is_published=True)
    
    # Other products to showcase under reviews (always 4 distinct items)
    related_products = Product.objects.filter(category=product.category, is_published=True).exclude(id=product.id)[:4]
    if len(related_products) < 4:
        exclude_ids = [product.id] + [p.id for p in related_products]
        more_products = Product.objects.filter(is_published=True).exclude(id__in=exclude_ids).order_by('sort_order')[:(4 - len(related_products))]
        related_products = list(related_products) + list(more_products)
        
    reviews = product.reviews.filter(is_approved=True)
    avg_val = reviews.aggregate(avg=Avg('rating'))['avg']
    reviews_avg = f"{avg_val:.1f}" if avg_val is not None else "5.0"
    
    # Route each product to its dedicated template file in store/products/
    if product.slug == 'royal-graduation-set' or (product.category and product.category.slug == 'graduation-set'):
        template_name = 'store/products/graduation_set.html'
    elif product.slug == 'senior-jacket' or (product.category and product.category.slug == 'jacket'):
        template_name = 'store/products/jacket.html'
    elif product.slug == 'cap-and-sash' or (product.category and product.category.slug == 'caps-sashes'):
        template_name = 'store/products/cap_and_sash.html'
    elif product.slug == 'custom-brooch' or (product.category and product.category.slug == 'brooches'):
        template_name = 'store/products/brooch.html'
    elif product.slug == 'senior-hoodie' or (product.category and product.category.slug == 'hoodie'):
        template_name = 'store/products/hoodie.html'
    else:
        template_name = 'store/products/detail.html'
        
    return render(request, template_name, {
        'product': product,
        'related_products': related_products,
        'reviews': reviews,
        'reviews_avg': reviews_avg,
        'sizes': ['XS', 'S', 'M', 'L', 'XL', '2XL', '3XL'],
    })


def gallery_view(request):
    gallery_items = GalleryItem.objects.filter(is_active=True)
    return render(request, 'store/gallery.html', {'gallery_items': gallery_items})


def policies_view(request):
    return render(request, 'store/policies.html')


def submit_review_view(request, slug):
    product = get_object_or_404(Product, slug=slug, is_published=True)
    if request.method == 'POST':
        author_name = request.POST.get('author_name', '').strip() or 'خرّيجة'
        try:
            rating = max(1, min(5, int(request.POST.get('rating', 5))))
        except (TypeError, ValueError):
            rating = 5
        comment = request.POST.get('comment', '').strip()
        
        if comment:
            ProductReview.objects.create(
                product=product,
                author_name=author_name,
                rating=rating,
                comment=comment,
                is_approved=True
            )
            messages.success(request, 'شكرًا لكِ! تم استلام تقييمكِ بنجاح.')
        else:
            messages.error(request, 'يرجى كتابة نص التقييم.')
            
    return redirect('store:product_detail', slug=slug)


@require_http_methods(["POST"])
def submit_suggestion_view(request):
    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body or '{}')
        else:
            data = request.POST
        name = (data.get('name') or '').strip()[:120]
        topic = (data.get('topic') or 'أخرى').strip()[:100]
        message_text = (data.get('message') or '').strip()
        if not message_text:
            return JsonResponse({'success': False, 'error': 'يرجى كتابة نص الاقتراح.'}, status=400)
        suggestion = CustomerSuggestion.objects.create(
            name=name,
            topic=topic,
            message=message_text,
        )
        return JsonResponse({'success': True, 'id': suggestion.id, 'message': 'شكراً لكِ! تم استلام اقتراحكِ وحفظه بنجاح.'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

