from django.urls import path, include

from frost.views import WorkListView, WorkDetailView, AppearanceDetailView, \
    PublicationListView, PublicationDetailView, PublicationInstanceDetailView

urlpatterns = [
    path("work_list/", WorkListView.as_view(), name="work_list"),
    path('work_detail/<slug:slug>/', WorkDetailView.as_view(),
         name='work_detail'),
    path('appearance_detail/<int:pk>/', AppearanceDetailView.as_view(),
         name='appearance_detail'),
    path('publication_list/', PublicationListView.as_view(), name='publication_list'),
    path('publication_detail/<slug:slug>/', PublicationDetailView.as_view(),
         name='publication_detail'),
    path('publication_instance_detail/<int:pk>/',
         PublicationInstanceDetailView.as_view(), name="publication_instance_detail"),
]
