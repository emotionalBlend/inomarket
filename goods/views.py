from django.shortcuts import render, get_object_or_404
from main.models import Product

def product_detail(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    return render(request, 'goods/product.html', {'product': product})