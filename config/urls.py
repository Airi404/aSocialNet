from django.contrib import admin
from django.urls import path, include 
from users import views as user_views
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static




urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('posts.urls')), # Esto conecta la raíz con las URLs de tu app
    path('register/', user_views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='logout.html'), name='logout'),
    path('perfil/', user_views.perfil, name='miperfil'),
    path('u/<str:username>/', user_views.perfil_publico, name='perfil_publico'),
    path('u/<str:username>/follow/', user_views.seguir_usuario, name='seguir_usuario'),
    path('notificaciones/leer/', user_views.marcar_notificaciones_leidas, name='leer_notificaciones'),
]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )