from django.shortcuts import render, redirect
from django.views.generic import CreateView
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
                # Устанавливаем точку сохранения для отката транзакции внутри блока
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
                            # Вместо вылета ошибки, "поднимаем" контролируемое исключение
                            raise ValueError(f"Извините, товара '{product.product_name}' недостаточно (в наличии: {product.stock_quantity})")

                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            price=item['price'],
                            quantity=quantity
                        )
                        total_cost += item['price'] * quantity
                        
                        product.stock_quantity -= quantity
                        product.save()

                    order.total_cost = total_cost
                    order.save()

                cart.clear()
                return render(request, 'orders/created.html', {'order': order})

            except ValueError as e:
                # Отлавливаем наше сообщение об остатках
                messages.error(request, str(e))
                # Возвращаем пользователя на ту же страницу оформления заказа
                return render(request, 'orders/create.html', {'cart': cart, 'form': form})
    else:
        form = OrderCreateForm()
    
    return render(request, 'orders/create.html', {'cart': cart, 'form': form})