from django.shortcuts import render, redirect
from main.models import Order, OrderItem
from .forms import OrderCreateForm
from cart.cart import Cart
from django.contrib import messages
from django.db import transaction


@transaction.atomic
def order_create(request):
    cart = Cart(request)
    if not cart:
        return redirect('cart:cart_detail')

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    order = form.save(commit=False)
                    if request.user.is_authenticated:
                        order.user = request.user
                    order.save()

                    total_cost = 0
                    for item in cart:
                        product = item['product']
                        quantity = item['quantity']

                        if product.stock_quantity < quantity:
                            # если товара не хватает — откатываем всю транзакцию
                            raise ValueError(
                                f"Товара «{product.product_name}» недостаточно "
                                f"(в наличии: {product.stock_quantity})"
                            )

                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            price=item['price'],
                            quantity=quantity,
                        )
                        total_cost += item['price'] * quantity
                        product.stock_quantity -= quantity
                        product.save()

                    order.total_price = total_cost
                    order.save()

                cart.clear()
                return render(request, 'orders/created.html', {'order': order})

            except ValueError as e:
                messages.error(request, str(e))
                return render(request, 'orders/create.html', {'cart': cart, 'form': form})
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                'first_name': request.user.first_name,
                'last_name':  request.user.last_name,
                'email':      request.user.email,
                'phone':      request.user.phone,
                'address':    request.user.address,
            }
        form = OrderCreateForm(initial=initial)

    return render(request, 'orders/create.html', {'cart': cart, 'form': form})