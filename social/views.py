from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import CommentForm, PostForm, ProfileForm
from .models import Follow, Post, Profile

User = get_user_model()


def signup(request):
    form = UserCreationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect('feed')
    return render(request, 'social/form.html', {'heading': 'Criar conta', 'form': form})


@login_required
def profile_edit(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(
        request.POST if request.method == 'POST' else None, request.FILES,
        initial={'name': request.user.first_name},
    )
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            photo = form.cleaned_data['photo']
            if photo:
                profile.photo = photo.read()
                profile.photo_type = {'PNG': 'image/png', 'JPEG': 'image/jpeg',
                                      'WEBP': 'image/webp'}[photo.image.format]
                profile.save(update_fields=['photo', 'photo_type'])
            if 'name' in request.POST:
                request.user.first_name = form.cleaned_data['name']
                request.user.save(update_fields=['first_name'])
        return redirect('person', username=request.user.username)
    return render(request, 'social/form.html', {
        'heading': 'Editar perfil', 'form': form, 'photo': True,
    })


def entries(posts):
    return posts.select_related('author').prefetch_related('likes', 'comments__author')


@login_required
def feed(request):
    form = PostForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        Post.objects.create(author=request.user, **form.cleaned_data)
        return redirect('person', username=request.user.username)
    people = User.objects.filter(followers__follower=request.user)
    return render(request, 'social/feed.html', {
        'form': form, 'heading': 'Meu feed', 'posts': entries(Post.objects.filter(author__in=people)),
    })


@login_required
def discover(request):
    people = User.objects.exclude(pk=request.user.pk).order_by('username')
    return render(request, 'social/people.html', {'people': people})


@login_required
def person(request, username):
    user = get_object_or_404(User, username=username)
    profile = Profile.objects.filter(user=user).defer('photo').first()
    return render(request, 'social/feed.html', {
        'heading': user.first_name or user.username,
        'person': user, 'profile': profile, 'posts': entries(user.posts.all()),
        'following': Follow.objects.filter(follower=request.user, target=user).exists(),
        'followers': User.objects.filter(following__target=user),
        'following_users': User.objects.filter(followers__follower=user),
    })


@login_required
@require_POST
def follow(request, username):
    user = get_object_or_404(User.objects.exclude(pk=request.user.pk), username=username)
    edge = Follow.objects.filter(follower=request.user, target=user)
    if request.POST.get('action') == 'remove':
        edge.delete()
    else:
        edge.get_or_create(follower=request.user, target=user)
    return redirect('person', username=username)


@login_required
def edit_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    form = PostForm(request.POST if request.method == 'POST' else None, instance=post)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('person', username=request.user.username)
    return render(request, 'social/form.html', {'heading': 'Editar mensagem', 'form': form})


@login_required
@require_POST
def delete_post(request, pk):
    get_object_or_404(Post, pk=pk, author=request.user).delete()
    return redirect('person', username=request.user.username)


@login_required
@require_POST
def interact(request, pk):
    post = get_object_or_404(Post, pk=pk)
    action = request.POST.get('action')
    if action == 'like':
        post.likes.add(request.user)
    elif action == 'unlike':
        post.likes.remove(request.user)
    elif action == 'comment':
        form = CommentForm(request.POST)
        if form.is_valid():
            form.instance.post = post
            form.instance.author = request.user
            form.save()
        else:
            return render(request, 'social/form.html', {
                'heading': 'Comentar', 'form': form,
            }, status=400)
    return redirect('person', username=post.author.username)


@login_required
def photo(request, username):
    profile = get_object_or_404(Profile, user__username=username)
    if not profile.photo:
        raise Http404
    response = HttpResponse(bytes(profile.photo), content_type=profile.photo_type)
    response['Cache-Control'] = 'private, max-age=300'
    return response
