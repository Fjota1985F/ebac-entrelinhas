from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Follow, Post

User = get_user_model()


class SocialTests(TestCase):
    def setUp(self):
        self.reader = User.objects.create_user(username='leitor')
        self.writer = User.objects.create_user(username='autora')
        self.other = User.objects.create_user(username='outra')
        self.post = Post.objects.create(author=self.writer, text='Post seguido')
        Post.objects.create(author=self.other, text='Post oculto')
        Follow.objects.create(follower=self.reader, target=self.writer)
        self.client.force_login(self.reader)

    def test_feed_only_includes_followed_accounts(self):
        response = self.client.get('/')
        self.assertContains(response, 'Post seguido')
        self.assertNotContains(response, 'Post oculto')

    def test_authenticated_user_can_interact_but_cannot_edit_anothers_post(self):
        api = APIClient()
        api.force_authenticate(self.reader)
        path = f'/api/posts/{self.post.pk}/'
        self.assertEqual(api.patch(path, {'text':'Editado'}).status_code, 403)
        self.assertEqual(api.put(path + 'like/').data['likes'], 1)
        self.assertEqual(api.post(path + 'comments/', {'text':'Comentário'}).status_code, 201)
        self.assertEqual(self.post.comments.count(), 1)

    def test_follow_unfollow_and_create_post(self):
        api = APIClient()
        api.force_authenticate(self.reader)
        follow = f'/api/people/{self.other.pk}/follow/'
        self.assertEqual(api.put(follow).status_code, 204)
        self.assertEqual(len(api.get('/api/posts/feed/').data), 2)
        self.assertEqual(api.delete(follow).status_code, 204)
        self.assertEqual(len(api.get('/api/posts/feed/').data), 1)
        self.assertEqual(api.post('/api/posts/', {'text':'Minha postagem'}).status_code, 201)

    def test_login_required_and_account_creation(self):
        self.client.logout()
        self.assertEqual(self.client.get('/').status_code, 302)
        self.assertEqual(self.client.post('/signup/', {
            'username': 'minhaconta', 'password1': 'teste-forte-pacote-93',
            'password2': 'teste-forte-pacote-93',
        }).status_code, 302)
        self.assertTrue(User.objects.get(username='minhaconta').check_password('teste-forte-pacote-93'))


    def test_profile_photo_is_validated_and_served(self):
        from io import BytesIO
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image

        file = BytesIO()
        Image.new('RGB', (16, 16), 'white').save(file, format='PNG')
        photo = SimpleUploadedFile('avatar.png', file.getvalue(), 'image/png')
        response = self.client.post('/profile/edit/', {'name':'Leitor', 'photo': photo})
        self.assertEqual(response.status_code, 302)
        response = self.client.get('/people/leitor/photo/')
        self.assertEqual(response['Content-Type'], 'image/png')
        self.assertEqual(response.content, file.getvalue())
