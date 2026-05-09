from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from main.models import Product, Category
from .forms import BackorderForm


def product_detail(request, product_id):
    product = get_object_or_404(Product, pk=product_id)

    # Похожие товары из той же категории
    similar_products = Product.objects.filter(
        category=product.category
    ).exclude(pk=product_id)[:4]

    # Заявка на отсутствующий товар
    if request.method == 'POST':
        backorder_form = BackorderForm(request.POST)
        if backorder_form.is_valid():
            backorder = backorder_form.save(commit=False)
            backorder.product = product
            if request.user.is_authenticated:
                backorder.user = request.user
            backorder.save()
            messages.success(
                request,
                f'Заявка на «{product.product_name}» оформлена! Мы уведомим вас о поступлении.'
            )
            return redirect('catalog:product_detail', product_id=product_id)
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
                'phone': request.user.phone,
            }
        backorder_form = BackorderForm(initial=initial)

    return render(request, 'goods/product.html', {
        'product': product,
        'similar_products': similar_products,
        'backorder_form': backorder_form,
    })


def category_detail(request, category_id):
    # Страница категории
    category = get_object_or_404(Category, pk=category_id)
    products = Product.objects.filter(category=category).select_related('category')
    return render(request, 'goods/category.html', {
        'category': category,
        'products': products,
    })