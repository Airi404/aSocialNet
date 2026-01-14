from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import UserRegisterForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from posts.models import Post
from django.shortcuts import get_object_or_404
from .models import Notification
from .forms import ProfileUpdateForm

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'¡Cuenta creada para {username}! Ya puedes iniciar sesión.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'register.html', {'form': form})


@login_required
def perfil(request):
    # Procesar el formulario de actualización
    if request.method == 'POST':
        p_form = ProfileUpdateForm(request.POST, instance=request.user.profile)
        if p_form.is_valid():
            p_form.save()
            messages.success(request, '¡Tu perfil ha sido actualizado!')
            return redirect('miperfil')
    else:
        p_form = ProfileUpdateForm(instance=request.user.profile)

    # Verificar si faltan datos
    perfil = request.user.profile
    perfil_incompleto = not perfil.bio or not perfil.location or not perfil.birth_date

    mis_posts = Post.objects.filter(user=request.user).order_by('-created_at')
    sugerencias = User.objects.exclude(id=request.user.id).order_by('-date_joined')[:3]

    return render(request, 'miperfil.html', {
        'mis_posts': mis_posts,
        'sugerencias': sugerencias,
        'p_form': p_form,
        'perfil_incompleto': perfil_incompleto
    })


# Vista para ver el perfil de otro usuario
def perfil_publico(request, username):
    persona = get_object_or_404(User, username=username)
    if request.user == persona:
        return redirect('miperfil')
    
    sus_posts = Post.objects.filter(user=persona).order_by('-created_at')
    esta_siguiendo = persona.profile.followers.filter(id=request.user.id).exists()
    
    return render(request, 'perfil_publico.html', {
        'persona': persona,
        'sus_posts': sus_posts,
        'esta_siguiendo': esta_siguiendo,
    })
@login_required
def seguir_usuario(request, username):
    persona_a_seguir = get_object_or_404(User, username=username)
    
    if persona_a_seguir != request.user:
        perfil = persona_a_seguir.profile
        if perfil.followers.filter(id=request.user.id).exists():
            # Dejar de seguir
            perfil.followers.remove(request.user)
        else:
            # Seguir
            perfil.followers.add(request.user)
            # CREAR NOTIFICACIÓN
            Notification.objects.create(
                to_user=persona_a_seguir,
                from_user=request.user,
                notification_type='follow'
            )
            
    return redirect('perfil_publico', username=username)

@login_required
def marcar_notificaciones_leidas(request):
    # Marcamos todas las notificaciones del usuario actual como leídas
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return redirect(request.META.get('HTTP_REFERER', 'home'))