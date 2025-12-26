from django.urls import path

from goods import views

app_name = 'goods'

urlpatterns = [
    path('product/<int:product_id>/', views.product_detail, name='product_detail')
]
