from django.views.generic import TemplateView

from .models import SiteContent

class SiteContentMixin:
    """Provides the single SiteContent instance to templates."""
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["content"] = SiteContent.objects.first()
        return context

class HomePageView(SiteContentMixin, TemplateView):
    template_name = "pages/home.html"

class AboutPageView(SiteContentMixin, TemplateView):
    template_name = "pages/about.html"

