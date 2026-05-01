from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Product, Category, CarBrand
from .forms import SearchForm
import json


def index(request):
    categories = Category.objects.all()
    car_brands = CarBrand.objects.prefetch_related('car_models').all()
    form = SearchForm()
    products = Product.objects.select_related('category').all()

    selected_category = request.GET.get('category')
    if selected_category:
        products = products.filter(category__category_id=selected_category)

    if "query" in request.GET:
        form = SearchForm(request.GET)
        if form.is_valid():
            query = form.cleaned_data["query"]
            products = products.filter(
                Q(product_name__icontains=query) | Q(description__icontains=query)
            )

    # Фильтр по марке/модели автомобиля
    selected_brand = request.GET.get('brand')
    selected_car_model = request.GET.get('car_model')
    if selected_car_model:
        products = products.filter(compatible_cars__model_id=selected_car_model)
    elif selected_brand:
        products = products.filter(compatible_cars__brand__brand_id=selected_brand)

    products = products.distinct()

    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    if price_min:
        products = products.filter(price__gte=price_min)
    if price_max:
        products = products.filter(price__lte=price_max)

    SORT_OPTIONS = {
        'price_asc':  'price',
        'price_desc': '-price',
        'name_asc':   'product_name',
        'stock_desc': '-stock_quantity',
    }
    sort = request.GET.get('sort', '')
    products = products.order_by(SORT_OPTIONS.get(sort, 'product_id'))

    # JSON для каскадного выпадающего списка моделей на клиенте
    models_json = json.dumps(
        {
            str(b.brand_id): [
                {'id': m.model_id, 'name': m.model_name}
                for m in b.car_models.all()
            ]
            for b in car_brands
        },
        ensure_ascii=False,
    )

    paginator = Paginator(products, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, "main/index.html", {
        "title": "Автолайн",
        "form": form,
        "products": page_obj,
        "page_obj": page_obj,
        "categories": categories,
        "selected_category": selected_category,
        "car_brands": car_brands,
        "models_json": models_json,
        "selected_brand": selected_brand,
        "selected_car_model": selected_car_model,
        "sort": sort,
        "price_min": price_min,
        "price_max": price_max,
    })


def contact(request):
    return render(request, "main/contact.html", {"title": "Контакты"})


def about(request):
    return render(request, "main/about.html", {"title": "О нас"})


def payment(request):
    return render(request, "main/payment.html", {"title": "Оплата"})
