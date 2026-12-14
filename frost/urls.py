from django.urls import path, include

from frost.views import WorkListView, WorkDetailView

urlpatterns = [
    path("work_list/", WorkListView.as_view(), name="work_list"),
    path('work_detail/<slug:slug>/', WorkDetailView.as_view(),
         name='work_detail'),
]
