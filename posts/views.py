from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required 
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.db.models import Q
from .models import Post, Comment
from .forms import PostForm

@login_required 
def home(request):
    # --- BUSCADOR ---
    query = request.GET.get('q')
    if query:
        users_found = User.objects.filter(username__icontains=query).exclude(id=request.user.id)
        return render(request, 'posts/home.html', {'users_found': users_found, 'query': query, 'modo': 'busqueda'})

    # --- PUBLICAR POST ---
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            return redirect('home')
    
    # --- FEED Y SUGERENCIAS ---
    seguidos = User.objects.filter(profile__followers=request.user)
    posts = Post.objects.filter(Q(user__in=seguidos) | Q(user=request.user)).distinct().order_by('-created_at')
    sugerencias = User.objects.exclude(Q(profile__followers=request.user) | Q(id=request.user.id)).distinct()[:5]

    return render(request, 'posts/home.html', {'posts': posts, 'sugerencias': sugerencias, 'modo': 'amigos'})

def explorar(request):
    posts = Post.objects.all().order_by('-created_at')
    sugerencias = User.objects.exclude(Q(profile__followers=request.user) | Q(id=request.user.id)).distinct()[:5] if request.user.is_authenticated else User.objects.all()[:5]
    return render(request, 'posts/home.html', {'posts': posts, 'sugerencias': sugerencias, 'modo': 'explorar'})
@login_required 
def like_post(request, pk):
    post = get_object_or_404(Post, id=pk)
    liked = False
    
    if request.user in post.likes.all():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
    
    # Cambiamos 'count' por 'total_likes' para que el JS lo encuentre
    return JsonResponse({
        'total_likes': post.likes.count(), 
        'liked': liked
    })

def add_comment(request, pk):
    post = get_object_or_404(Post, id=pk)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            comment = Comment.objects.create(post=post, user=request.user, content=content)
            # Cambiamos 'username' por 'user' para sincronizar con el JS
            return JsonResponse({
                'user': comment.user.username, 
                'content': comment.content, 
                'count': post.comments.count()
            })
    return JsonResponse({'error': 'invalid'}, status=400)