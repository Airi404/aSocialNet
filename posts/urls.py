from django.urls import path
from . import views

urlpatterns = [
    path('like/<int:pk>/', views.like_post, name='like_post'),
    path('comment/<int:pk>/', views.add_comment, name='add_comment'), 
    path('', views.explorar, name='explorar'),
    path('feed/', views.home, name='home'), # El feed de amigos ahora es /feed/
    
]