from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from social import api, views

router = DefaultRouter()
router.register('posts', api.PostViewSet)
router.register('people', api.PersonViewSet)
urlpatterns = [
    path('', views.feed, name='feed'),
    path('people/', views.discover, name='discover'),
    path('people/<str:username>/', views.person, name='person'),
    path('people/<str:username>/follow/', views.follow, name='follow'),
    path('people/<str:username>/photo/', views.photo, name='photo'),
    path('signup/', views.signup, name='signup'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('post/<int:pk>/edit/', views.edit_post, name='edit_post'),
    path('post/<int:pk>/delete/', views.delete_post, name='delete_post'),
    path('post/<int:pk>/interact/', views.interact, name='interact'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('api/', include(router.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
