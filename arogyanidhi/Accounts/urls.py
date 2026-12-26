from django.urls import path
from . import views



urlpatterns = [
    path('', views.index, name='index'),
    path('register/',views.register, name='register'),
    path('logins/',views.logins, name='login'),
    path('logout/', views.logout, name='logout'),
    path('about/',views.about, name='about'),
    path('contact/',views.contact, name='contact'),
    path('donate/',views.donate, name='donate'),
   
  
]
