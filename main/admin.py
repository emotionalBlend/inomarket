from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Cart, CartItem, Product, Order, OrderItem, Role, UserRole, Category, Backorder


# from .models import Product

# @admin.register(Product)
# class ProductsAdmin(admin.ModelAdmin):
#     list_display = ('name', 'slug', 'quantity', 'price')  # Поля, которые будут отображаться в списке
#     search_fields = ('name',)  # Поля, по которым будет доступен поиск
#     prepopulated_fields = {'slug': ('name',)}

class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')
    list_filter = ('is_staff', 'is_superuser', 'is_active')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (('Personal info'), {'fields': ('first_name', 'last_name', 'email', 'phone')}),
        (('Permissions'), {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        # (('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        }),
    )
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('username',)
    filter_horizontal = ('groups', 'user_permissions',)

admin.site.register(User, UserAdmin)

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('cart_id', 'user')
    search_fields = ('user__username',)

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart_item_id', 'product', 'cart', 'quantity')
    search_fields = ('product__product_name',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('product_id', 'product_name', 'price', 'stock_quantity')
    search_fields = ('product_name',)
    prepopulated_fields = {'slug': ('product_name',)}

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']
    extra = 0
    readonly_fields = ['get_cost']
    fields = ['product', 'price', 'quantity', 'get_cost']
    
    def get_cost(self, obj):
        return obj.get_cost()
    get_cost.short_description = 'Стоимость'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_id', 'created_at', 'user', 'first_name', 'last_name', 
                    'total_price', 'status', 'delivery_method', 'payment_method']
    list_filter = ['status', 'created_at', 'delivery_method', 'payment_method']
    search_fields = ['order_id', 'first_name', 'last_name', 'email', 'phone', 'address']
    inlines = [OrderItemInline]
    readonly_fields = ['created_at', 'updated_at', 'total_price']
    fieldsets = (
        (None, {
            'fields': ('user', 'status', 'total_price')
        }),
        ('Контактная информация', {
            'fields': ('first_name', 'last_name', 'email', 'phone')
        }),
        ('Доставка и оплата', {
            'fields': ('address', 'delivery_method', 'payment_method')
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Дополнительно', {
            'fields': ('comment',),
            'classes': ('collapse',)
        }),
    )

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product', 'price', 'quantity', 'get_cost']
    list_filter = ['order__status']
    search_fields = ['order__order_id', 'product__product_name']
    
    def get_cost(self, obj):
        return obj.get_cost()
    get_cost.short_description = 'Стоимость'

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('role_id', 'role_name')
    search_fields = ('role_name',)

@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ('user', 'role')
    search_fields = ('user__username', 'role__role_name')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('category_id', 'category_name')
    search_fields = ('category_name',)

@admin.register(Backorder)
class BackorderAdmin(admin.ModelAdmin):
    list_display = ('backorder_id', 'product', 'quantity', 'status', 'request_date')
    search_fields = ('product__product_name',)