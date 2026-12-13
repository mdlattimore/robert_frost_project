from django.contrib import admin

from .models import Work, Publication, Appearance, PublicationInstance


class AppearanceInline(admin.TabularInline):
    model = Appearance
    exclude = ('work_text', 'appearance_notes',)
    extra = 0

@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ['name',]
    ordering = ('name',)

@admin.register(PublicationInstance)
class PublicationInstanceAdmin(admin.ModelAdmin):
    list_display = ['__str__',]

@admin.register(Work)
class WorkAdmin(admin.ModelAdmin):
    list_display = ['title',]
    ordering = ('title',)
    inlines = [AppearanceInline,]

@admin.register(Appearance)
class AppearanceAdmin(admin.ModelAdmin):
    list_display = ['work', 'publication_instance', 'first_appearance',
        'first_primary_collection_appearance', 'textual_variant',]
    ordering = ('work',)

