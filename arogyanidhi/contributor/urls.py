from django.urls import path
from.import views
urlpatterns=[
    path('contributor-dashboard',views.contributor_dash,name="contributor_dashboard"),
    path('add-contribution/', views.add_contribution, name='add_contribution'),
    path('contributor/download-certificate/', views.download_certificate, name='download_certificate'),
    path('contributor/generate-certificate/<int:contribution_id>/', views.generate_certificate, name='generate_certificate'),
    path('contributor/add_details/', views.contributor_add_details, name="contributor_add_details"),
    path('contributor/view_profile/', views.contributor_view_profile, name="contributor_view_profile"),
    path('contributor/edit_profile/', views.contributor_edit_profile, name="contributor_edit_profile"),
]