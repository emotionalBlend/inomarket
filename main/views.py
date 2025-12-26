from django.http import HttpResponse
from django.http import JsonResponse
from django.shortcuts import render
from .models import Product
from .forms import SearchForm


def index(request):
    context = {"title": "Иномаркет", "content": "Главная страница - main"}
    form = SearchForm()
    products = Product.objects.all()

    if "query" in request.GET:
        form = SearchForm(request.GET)
        if form.is_valid():
            query = form.cleaned_data["query"]
            products = products.filter(product_name__icontains=query)

    products = products[:10]

    return render(
        request,
        "main/index.html",
        {"form": form, "products": products, "context": context},
    )


# def search_products(request):
#     if request.is_ajax() and request.method == "GET":
#         query = request.GET.get("query", "")
#         products = Product.objects.filter(product_name__icontains=query)[
#             :10
#         ]
#         results = [
#             {
#                 "product_name": product.product_name,
#                 "slug": product.slug,
#                 "stock_quantity": product.stock_quantity,
#                 "price": str(product.price),
#             }
#             for product in products
#         ]
#         return JsonResponse(results, safe=False)


# def search_products(request):
#     if request.is_ajax() and request.method == 'GET':
#         query = request.GET.get('query', '')
#         products = Products.objects.filter(name__icontains=query)[:10]  # Ограничьте до 10 результатов
#         results = []
#         for product in products:
#             results.append({
#                 'name': product.name,
#                 'quantity': product.quantity,
#                 'price': str(product.price),
#                 'slug': product.slug  # Предполагая, что вам нужно для кнопки "В корзину"
#             })
#         return JsonResponse(results, safe=False)


def cart(request):
    context = {"title": "Корзина", "content": ""}

    return render(request, "main/cart.html", context)


def contact(request):
    context = {"title": "Контакты", "content": ""}

    return render(request, "main/contact.html", context)


def profile(request):
    context = {"title": "Профиль", "content": ""}

    return render(request, "accounts\profile.html", context)


def about(request):
    return HttpResponse("About page")
