from django.db import models
from django.utils.text import slugify


# Create your models here.
class Publication(models.Model):
    PUBTYPE_CHOICES = (
        ("Book", "Book"),
        ("Periodical ", "Periodical"),
        ("Letter", "Letter"),
        ("Other", "Other"),
    )
    name = models.CharField(max_length=200)
    publication_type = models.CharField(max_length=20, choices=PUBTYPE_CHOICES)
    publisher = models.CharField(max_length=200, blank=True, null=True)
    book_published_year = models.PositiveIntegerField(blank=True, null=True)
    edition = models.CharField(max_length=200, blank=True, null=True)
    printing = models.CharField(max_length=200, blank=True, null=True)
    state = models.CharField(max_length=200, blank=True, null=True)
    publication_notes = models.TextField(blank=True, null=True)
    owned = models.BooleanField(default=True)

    slug = models.SlugField(max_length=255, blank=True, unique=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Work(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=255, blank=True, unique=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Appearance(models.Model):
    work = models.ForeignKey(
        Work,
        on_delete=models.CASCADE,
        related_name="appearances",
    )

    work_text = models.TextField(blank=True, null=True)

    publication = models.ForeignKey(
        Publication,
        on_delete=models.CASCADE,
    )

    # if periodical
    periodical_publication_date = models.CharField(
        max_length=200, blank=True, null=True
    )
    volume = models.CharField(max_length=100, blank=True, null=True)
    issue = models.CharField(max_length=100, blank=True, null=True)
    first_appearance = models.BooleanField(default=False, help_text="Is the "
                                                                    "first "
                                                                    "appearance in any publication?")
    first_book_appearance = models.BooleanField(default=False, help_text="Is "
                                                                         "the first appearance in a book?")
    textual_variant = models.BooleanField(default=False, help_text="Contains "
                                                                   "a textual variant from the version first published in one of Frost’s principal poetry collections.", verbose_name="Contains Textual Variant")
    appearance_notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.work.title} ({self.publication})"