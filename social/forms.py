from django import forms
from .models import Profile, Post, Comment


class ProfileForm(forms.ModelForm):
    name = forms.CharField(label='Nome público', required=False, max_length=150)
    photo = forms.ImageField(label='Foto de perfil', required=False)

    class Meta:
        model = Profile
        fields = ['photo']

    def clean_photo(self):
        photo = self.cleaned_data['photo']
        if photo and 'photo' in self.files:
            if photo.size > 2 * 1024 * 1024 or photo.image.format not in {'PNG', 'JPEG', 'WEBP'}:
                raise forms.ValidationError('Use PNG, JPEG ou WebP com até 2 MB.')
        return photo


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['text']
        labels = {'text': 'Mensagem'}
        widgets = {'text': forms.Textarea(attrs={'rows': 3})}


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
