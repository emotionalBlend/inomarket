from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from cart.cart import Cart
from .forms import CustomRegisterForm, ProfileForm
from main.models import User, Order
from django.contrib import messages


def register(request):
    if request.method == 'POST':
        form = CustomRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            # Автоматически формируем username из email (часть до @)
            base_username = form.cleaned_data['email'].split('@')[0]
            username = base_username
            suffix = 1
            while User.objects.filter(username=username).exists():
                username = f'{base_username}{suffix}'
                suffix += 1
            user.username = username
            user.save()
            login(request, user)
            return redirect('main:index')
    else:
        form = CustomRegisterForm()

    return render(request, 'registration/registration.html', {
        'form': form
    })



@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные профиля успешно обновлены!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Произошла ошибка при обновлении профиля.')
    else:
        form = ProfileForm(instance=request.user)

    # prefetch_related чтобы не делать лишние запросы в шаблоне
    orders = (
        Order.objects
        .filter(user=request.user)
        .prefetch_related('items__product')
        .order_by('-created_at')
    )

    cart = Cart(request)

    context = {
        'form': form,
        'orders': orders,
        'cart': cart,
        'title': f'Профиль — {request.user.username}',
    }

    return render(request, 'accounts/profile.html', context)