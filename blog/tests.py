from django.test import TestCase
from django.contrib.auth.models import User
from django.http import Http404
from django.test import RequestFactory
from django.urls import reverse
from .models import Comment, Post
from .views import post_edit


class BlogViewTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username='author', password='test-password')
        self.post = Post.objects.create(
            author=self.author,
            title='Original title',
            text='Original text',
        )

    def test_comment_can_be_submitted(self):
        response = self.client.post(
            reverse('add_comment_to_post', args=[self.post.pk]),
            {'author': 'Reader', 'text': 'A comment'},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('post_detail', args=[self.post.pk]))
        self.assertTrue(
            Comment.objects.filter(post=self.post, author='Reader', text='A comment').exists()
        )

    def test_only_author_can_edit_post(self):
        other_user = User.objects.create_user(username='other', password='test-password')
        request = RequestFactory().get(
            reverse('post_edit', args=[self.post.pk])
        )
        request.user = other_user

        with self.assertRaises(Http404):
            post_edit(request, self.post.pk)

    def test_edit_preserves_post_author(self):
        self.client.force_login(self.author)

        response = self.client.post(
            reverse('post_edit', args=[self.post.pk]),
            {'title': 'Updated title', 'text': 'Updated text'},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('post_detail', args=[self.post.pk]))
        self.post.refresh_from_db()
        self.assertEqual(self.post.author, self.author)
        self.assertEqual(self.post.title, 'Updated title')
