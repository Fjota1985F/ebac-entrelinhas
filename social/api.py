from django.contrib.auth import get_user_model
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, SAFE_METHODS, BasePermission
from rest_framework.response import Response
from .models import Comment, Follow, Post

User = get_user_model()


class AuthorWrites(BasePermission):
    def has_object_permission(self, request, view, post):
        if view.action in ('like', 'comments'):
            return True
        return request.method in SAFE_METHODS or request.user == post.author


class PostSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source='author.username', read_only=True)
    likes = serializers.IntegerField(source='likes.count', read_only=True)

    class Meta:
        model = Post
        fields = ('id', 'author', 'text', 'created', 'likes')


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source='author.username', read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'author', 'text', 'created')


class PostViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated, AuthorWrites)
    serializer_class = PostSerializer
    queryset = Post.objects.select_related('author')

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=False)
    def feed(self, request):
        posts = self.queryset.filter(author__followers__follower=request.user)
        return Response(self.get_serializer(posts, many=True).data)

    @action(detail=True, methods=['put', 'delete'])
    def like(self, request, pk=None):
        post = self.get_object()
        if request.method == 'PUT':
            post.likes.add(request.user)
        else:
            post.likes.remove(request.user)
        return Response({'likes': post.likes.count()})

    @action(detail=True, methods=['get', 'post'])
    def comments(self, request, pk=None):
        post = self.get_object()
        if request.method == 'GET':
            return Response(CommentSerializer(post.comments.all(), many=True).data)
        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(post=post, author=request.user)
        return Response(serializer.data, status=201)


class PersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name')


class PersonViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = (IsAuthenticated,)
    queryset = User.objects.order_by('username')
    serializer_class = PersonSerializer

    @action(detail=True, methods=['put', 'delete'])
    def follow(self, request, pk=None):
        user = self.get_object()
        if user == request.user:
            return Response({'detail': 'Escolha outra pessoa.'}, status=400)
        edge = Follow.objects.filter(follower=request.user, target=user)
        if request.method == 'PUT':
            edge.get_or_create(follower=request.user, target=user)
        else:
            edge.delete()
        return Response(status=204)
