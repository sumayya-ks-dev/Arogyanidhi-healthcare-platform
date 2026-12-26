from django.urls import path
from.import views
urlpatterns=[
    path('home/', views.patient_home, name='patient_home'),
    path('p-home/', views.phome, name='p_home'),
    path('user-dashboard',views.patient_dash,name="patient_dashboard"),
    path('change_password/', views.change_password, name='change_password'),
    path('view-status/',views.view_status,name="view_status"),
    path('patient_add_details/',views.patient_add_details,name="patient_add_details"),
    path('notifications/',views.patient_notifications,name='patient_notifications'),
    
]

