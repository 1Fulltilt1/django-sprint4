import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from blog.models import Category, Post


@pytest.mark.django_db
def test_deleted_category_fallback_on_public_post_and_profile(client):
    author = get_user_model().objects.create_user(username='author')
    category = Category.objects.create(title='Категория', slug='category')
    post = Post.objects.create(
        title='Пост без категории',
        text='Текст',
        pub_date=timezone.now(),
        author=author,
        category=category,
    )
    category.delete()

    for url in (
        reverse('blog:post_detail', args=(post.pk,)),
        reverse('blog:profile', args=(author.username,)),
    ):
        response = client.get(url)
        assert response.status_code == 200
        content = response.content.decode()
        assert 'Без категории' in content
        assert 'Выбранная категория снята с публикации админом' not in content


@pytest.mark.django_db
def test_edit_username_profile_is_public_and_has_distinct_edit_url(client):
    user = get_user_model().objects.create_user(username='edit')
    profile_url = reverse('blog:profile', args=(user.username,))
    edit_url = reverse('blog:edit_profile', args=(user.username,))

    assert profile_url == '/profile/edit/'
    assert edit_url == '/profile/edit/edit/'
    assert profile_url != edit_url
    assert client.get(profile_url).status_code == 200
