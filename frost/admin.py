# from django.contrib import admin
#
# from .models import Work, Publication, Appearance, PublicationInstance
#
#
# class AppearanceInline(admin.TabularInline):
#     model = Appearance
#     exclude = ('work_text', 'appearance_notes',)
#     extra = 0
#
# @admin.register(Publication)
# class PublicationAdmin(admin.ModelAdmin):
#     list_display = ['name',]
#     ordering = ('name',)
#
# @admin.register(PublicationInstance)
# class PublicationInstanceAdmin(admin.ModelAdmin):
#     list_display = ['__str__',]
#
# @admin.register(Work)
# class WorkAdmin(admin.ModelAdmin):
#     list_display = ['title',]
#     ordering = ('title',)
#     inlines = [AppearanceInline,]
#
# @admin.register(Appearance)
# class AppearanceAdmin(admin.ModelAdmin):
#     list_display = ['work', 'publication_instance', 'first_appearance',
#         'first_primary_collection_appearance', 'textual_variant',]
#     ordering = ('work',)
#

from django import forms
from django.contrib import admin
from markdownx.widgets import AdminMarkdownxWidget

from .models import Work, Publication, Appearance, PublicationInstance


class AppearanceAdminForm(forms.ModelForm):

    class Meta:
        model = Appearance
        fields = "__all__"
        widgets = {
            "work_text": AdminMarkdownxWidget(
                attrs={
                    "rows": 25,
                    "cols": 100,
                }
            ),
        }


class AppearanceInline(admin.TabularInline):
    model = Appearance
    exclude = ("work_text", "appearance_notes")
    extra = 0
    show_change_link = True


@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ["name"]
    ordering = ("name",)


@admin.register(PublicationInstance)
class PublicationInstanceAdmin(admin.ModelAdmin):
    list_display = ["__str__"]


@admin.register(Work)
class WorkAdmin(admin.ModelAdmin):
    list_display = ["title"]
    ordering = ("title",)
    inlines = [AppearanceInline]


@admin.register(Appearance)
class AppearanceAdmin(admin.ModelAdmin):
    form = AppearanceAdminForm

    list_display = [
        "work",
        "publication_instance",
        "first_appearance",
        "first_primary_collection_appearance",
        "is_reference_text",
        "textual_variant",
    ]

    ordering = ("work__title",)

    list_select_related = (
        "work",
        "publication_instance",
        "publication_instance__publication",
    )