from django.contrib import admin

from .models import Work, Publication, Appearance

class AppearanceInline(admin.TabularInline):
    model = Appearance
    exclude = ('work_text', 'appearance_notes',)
    extra = 0

@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ['name',]
    ordering = ('name',)

@admin.register(Work)
class WorkAdmin(admin.ModelAdmin):
    list_display = ['title',]
    ordering = ('title',)
    inlines = [AppearanceInline,]

@admin.register(Appearance)
class AppearanceAdmin(admin.ModelAdmin):
    list_display = ['work', 'publication', 'first_appearance',
        'first_book_appearance', 'textual_variant',]
    ordering = ('work',)

