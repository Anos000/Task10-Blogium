from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import Category, Post

# Сколько постов показывать на главной странице:
N_POSTS_LIMIT = 5


def get_posts_queryset():
    """
    Базовый queryset для всех страниц с постами.

    Условия:
    - Пост опубликован (is_published=True).
    - Категория поста опубликована (category__is_published=True).
    - Дата публикации поста не позднее текущего момента (pub_date <= now).
    ВАЖНО: локацию НЕ фильтруем по is_published — это как раз требуют тесты.
    """
    return (
        Post.objects.filter(
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now(),
        )
        .select_related('author', 'location', 'category')
    )


def index(request):
    """
    Главная страница.

    В контекст передаём:
    - post_list — не более N_POSTS_LIMIT последних постов,
      отсортированных по убыванию pub_date.
    """
    post_list = (
        get_posts_queryset()
        .order_by('-pub_date')[:N_POSTS_LIMIT]
    )
    context = {
        'post_list': post_list,
    }
    return render(request, 'blog/index.html', context)


def post_detail(request, post_id):
    """
    Страница отдельного поста.

    Должна отдавать 404, если:
    - пост не опубликован (is_published=False), ИЛИ
    - дата публикации в будущем (pub_date > now), ИЛИ
    - категория поста не опубликована (category.is_published=False).

    При этом:
    - статус локации (location.is_published) НЕ влияет на доступность поста.
    """
    post = get_object_or_404(
        get_posts_queryset(),
        pk=post_id,
    )
    context = {
        'post': post,
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    """
    Страница постов одной категории.

    Условия:
    - сама категория должна быть опубликована (is_published=True),
      иначе 404;
    - показываем только опубликованные посты этой категории
      с pub_date <= now (это уже заложено в get_posts_queryset);
    - сортировка по убыванию pub_date;
    - в контексте:
        * category — объект категории;
        * post_list — список постов этой категории.
    """
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )
    post_list = (
        get_posts_queryset()
        .filter(category=category)
        .order_by('-pub_date')
    )
    context = {
        'category': category,
        'post_list': post_list,
    }
    return render(request, 'blog/category.html', context)
