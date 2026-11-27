from .models import Cart

def cart_processor(request):
    cart = None
    session_key = request.session.session_key
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if not cart and session_key:
            cart = Cart.objects.filter(session_key=session_key).first()
    elif session_key:
        cart = Cart.objects.filter(session_key=session_key).first()
        
    return {
        'cart': cart,
        'cart_count': cart.total_count if cart else 0,
    }

