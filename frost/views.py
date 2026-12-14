from django.shortcuts import render
from django.views.generic import ListView, DetailView

from frost.models import Work


class WorkListView(ListView):
    model = Work
    template_name = "frost/work_list.html"
    context_object_name = "works"


class WorkDetailView(DetailView):
    model = Work
    template_name = "frost/work_detail.html"
    context_object_name = "work"

