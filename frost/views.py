from django.db.models import F
from django.views.generic import ListView, DetailView

from frost.models import Work, Appearance, Publication, PublicationInstance


class WorkListView(ListView):
    model = Work
    template_name = "frost/work_list.html"
    context_object_name = "works"
    ordering = "title"


class WorkDetailView(DetailView):
    model = Work
    template_name = "frost/work_detail.html"
    context_object_name = "work"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["appearances"] = (
            self.object.appearances.select_related(
                "publication_instance__publication")
            .order_by(
                "-first_appearance",
                F("publication_instance__publication_year").asc(
                    nulls_last=True),
                F("publication_instance__publication_month").asc(
                    nulls_last=True),
                F("publication_instance__publication_day").asc(nulls_last=True),
                "publication_instance__publication__name",
                "pk",
            )
        )
        return context


class AppearanceDetailView(DetailView):
    model = Appearance
    template_name = "frost/appearance_detail.html"
    context_object_name = "appearance"


class PublicationListView(ListView):
    model = Publication
    template_name = "frost/publication_list.html"
    context_object_name = "publication"
    ordering = "name"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        sort = self.request.GET.get("sort", "publication")

        publications = Publication.objects.all()

        if sort == "alphabetical":
            publications = publications.order_by(
                "name",
            )
        else:
            sort = "publication"
            publications = publications.order_by(
                F("year_first_published").asc(nulls_last=True),

            )

        context["publications"] = publications
        context["sort"] = sort

        return context


class PublicationDetailView(DetailView):
    model = Publication
    template_name = "frost/publication_detail.html"
    context_object_name = "publication"


class PublicationInstanceDetailView(DetailView):
    model = PublicationInstance
    template_name = "frost/publication_instance_detail.html"
    context_object_name = "publication_instance"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        sort = self.request.GET.get("sort", "publication")

        appearances = Appearance.objects.filter(
            publication_instance=self.object
        ).select_related("work")

        if sort == "alphabetical":
            appearances = appearances.order_by(
                "work__title",
            )
        else:
            sort = "publication"
            appearances = appearances.order_by(
                "pagination_sequence",
                F("page_number").asc(nulls_last=True),
                "position_on_page",
                "work__title",
            )

        context["appearances"] = appearances
        context["sort"] = sort

        return context
