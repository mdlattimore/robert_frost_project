from django.shortcuts import render
from django.views.generic import ListView, DetailView

from frost.models import Work, Appearance


class WorkListView(ListView):
    model = Work
    template_name = "frost/work_list.html"
    context_object_name = "works"
    ordering = "title"


class WorkDetailView(DetailView):
    model = Work
    template_name = "frost/work_detail.html"
    context_object_name = "work"


class AppearanceDetailView(DetailView):
    model = Appearance
    template_name = "frost/appearance_detail.html"
    context_object_name = "appearance"

