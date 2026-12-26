from django.urls import path
from.import views
urlpatterns=[
    path('staff-dashboard/',views.staff_dash,name="staff_dashboard"),
    path('add-details/', views.staff_add_details, name="staff_add_details"),
    path('view-details/<int:patient_id>/', views.patient_view_details, name='patient_view_details'),
    path('allocate-amount/', views.allocate_amount, name='allocate_amount'),
    path('view-profile/', views.staff_view_profile, name='staff_view_profile'),
    path('edit-profile/', views.staff_edit_profile, name='staff_edit_profile'),
    path('assign-priority/<int:patient_id>/', views.assign_priority, name='assign_priority')
]