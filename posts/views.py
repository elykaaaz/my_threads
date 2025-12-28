from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .models import Post
from .forms import PostForm

# Регистрация
def register_view(request):
    if request.user.is_authenticated:
        return redirect('post_list')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('post_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

# Вход
def login_view(request):
    if request.user.is_authenticated:
        return redirect('post_list')
    
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('post_list')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})

# Выход
def logout_view(request):
    logout(request)
    return redirect('login')

# Список постов текущего пользователя
@login_required(login_url='login')
def post_list(request):
    # Показываем посты только текущего пользователя
    posts = Post.objects.filter(user=request.user)
    return render(request, 'posts/post_list.html', {'posts': posts})

# Создание поста
@login_required(login_url='login')
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES) 
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            return redirect('post_list')
    else:
        form = PostForm()
    return render(request, 'posts/post_form.html', {'form': form, 'title': 'Новый пост'})

# Редактирование поста
@login_required(login_url='login')
def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk, user=request.user)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('post_list')
    else:
        form = PostForm(instance=post)
    return render(request, 'posts/post_form.html', {'form': form, 'title': 'Редактировать пост'})

# Удаление поста
@login_required(login_url='login')
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, user=request.user)
    
    if request.method == 'POST':
        post.delete()
        return redirect('post_list')
        
    return render(request, 'posts/post_confirm_delete.html', {'post': post})

def all_posts(request):
    """Отображение постов всех пользователей для всех (даже неавторизованных)"""
    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'posts/post_list.html', {'posts': posts, 'title': 'Все посты'})
