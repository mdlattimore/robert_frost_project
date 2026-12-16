from datetime import date

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils.text import slugify
from markdownx.utils import markdownify


# Create your models here.
class Publication(models.Model):
    PUBTYPE_CHOICES = (
        ("Book", "Book"),
        ("Periodical", "Periodical"),
        ("Pamphlet", "Pamphlet"),
        ("Broadside", "Broadside"),
        ("Manuscript", "Manuscript"),
        ("Letter", "Letter"),
        ("Other", "Other"),
    )
    name = models.CharField(max_length=200)
    year_first_published = models.PositiveSmallIntegerField(
        blank=True, null=True,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(9999),
        ]
    )
    publication_type = models.CharField(max_length=20, choices=PUBTYPE_CHOICES)
    is_primary_collection = models.BooleanField(
        default=False,
        help_text=(
            "One of Frost's principal collections "
            "of original poetry."
        ),
    )
    publication_notes = models.TextField(blank=True, null=True)

    slug = models.SlugField(max_length=255, blank=True, unique=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("publication_detail", args=[self.slug])

    def __str__(self):
        return self.name


class PublicationInstance(models.Model):
    # all types
    publication = models.ForeignKey(
        Publication,
        on_delete=models.CASCADE,
        related_name="instances",
    )

    class Month(models.IntegerChoices):
        JANUARY = 1, "January"
        FEBRUARY = 2, "February"
        MARCH = 3, "March"
        APRIL = 4, "April"
        MAY = 5, "May"
        JUNE = 6, "June"
        JULY = 7, "July"
        AUGUST = 8, "August"
        SEPTEMBER = 9, "September"
        OCTOBER = 10, "October"
        NOVEMBER = 11, "November"
        DECEMBER = 12, "December"

    publication_month = models.PositiveSmallIntegerField(
        choices=Month.choices,
        null=True,
        blank=True,
    )

    publication_day = models.PositiveSmallIntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(31)]
    )

    publication_year = models.PositiveSmallIntegerField(
        null=True, blank=True,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(9999),
        ]
    )

    publisher = models.CharField(max_length=200, blank=True, null=True)
    publication_place = models.CharField(max_length=200, blank=True, null=True)

    # books
    edition = models.PositiveIntegerField(blank=True, null=True)
    edition_qualifier = models.CharField(max_length=200, blank=True,
                                         null=True, help_text="Edition "
                                                              "qualifier for "
                                                              "the "
                                                              "publication, "
                                                              "e.g. 'First "
                                                              "American "
                                                              "edition'.")
    printing = models.PositiveIntegerField(blank=True, null=True)
    state = models.PositiveIntegerField(blank=True, null=True)

    # periodicals
    volume = models.CharField(max_length=200, blank=True, null=True)
    issue = models.CharField(max_length=200, blank=True, null=True)
    issue_qualifier = models.CharField(max_length=200, blank=True, null=True)

    # letters
    letter_from = models.CharField(max_length=200, blank=True, null=True)
    letter_to = models.CharField(max_length=200, blank=True, null=True)

    # all
    bibliographic_reference = models.CharField(max_length=200, blank=True,
                                               null=True)
    publication_instance_notes = models.TextField(blank=True, null=True)

    owned = models.BooleanField(default=False)

    def clean(self):
        super().clean()

        year: int | None = self.publication_year
        month: int | None = self.publication_month
        day: int | None = self.publication_day

        errors = {}

        if month is not None and year is None:
            errors["publication_month"] = (
                "A publication month requires a publication year."
            )

        if day is not None and month is None:
            errors["publication_day"] = (
                "A publication day requires a publication month."
            )

        # Line below is correct but confuses PyCharm type checkers. Changed
        # type-checking to be explicit
        # if all(value is not None for value in (year, month, day)):
        if year is not None and month is not None and day is not None:
            try:
                date(year, month, day)
            except ValueError:
                errors["publication_day"] = (
                    "Invalid calendar date."
                )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        pub_type = self.publication.publication_type
        publication_date = self.formatted_publication_date

        if pub_type == "Book":
            details = []

            if self.edition:
                details.append(f"Ed. {self.edition}")

            if self.printing:
                details.append(f"Printing {self.printing}")

            if self.state:
                details.append(f"State {self.state}")

            description = (
                f"{self.publication} ({publication_date})"
            )

            if details:
                description += " | " + " | ".join(details)

            return description

        elif pub_type == "Periodical":
            details = []

            if self.volume:
                details.append(f"Vol. {self.volume}")

            if self.issue:
                details.append(f"No. {self.issue}")

            description = (
                f"{self.publication} ({publication_date})"
            )

            if details:
                description += " | " + " | ".join(details)

            return description

        elif pub_type == "Letter":
            sender = self.letter_from or "Unknown"
            recipient = self.letter_to or "Unknown"

            return (
                f"Letter from {sender} to {recipient} "
                f"({publication_date})"
            )

        return f"{self.publication} ({publication_date})"

    @property
    def formatted_publication_date(self):
        if not self.publication_year:
            return "n.d."

        if not self.publication_month:
            return str(self.publication_year)

        month = self.get_publication_month_display()

        if not self.publication_day:
            return f"{month} {self.publication_year}"

        return f"{month} {self.publication_day}, {self.publication_year}"


def public_domain_cutoff():
    return date.today().year - 95


class WorkQuerySet(models.QuerySet):

    def in_public_domain(self):
        return self.filter(
            first_publication_year__lt=public_domain_cutoff()
        )


class Work(models.Model):
    title = models.CharField(max_length=200)
    first_line = models.CharField(max_length=200, blank=True, null=True)
    first_publication_year = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(9999),
        ],
    )
    work_notes = models.TextField(blank=True, null=True)
    slug = models.SlugField(max_length=255, blank=True, unique=True)

    objects = WorkQuerySet.as_manager()

    @property
    def in_public_domain(self):
        if self.first_publication_year is None:
            return None

        return self.first_publication_year < public_domain_cutoff()

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("work_detail", args=[self.slug])

    def __str__(self):
        return self.title


class Appearance(models.Model):

    work = models.ForeignKey(
        Work,
        on_delete=models.CASCADE,
        related_name="appearances",
    )

    work_text = models.TextField(
        blank=True,
        null=True,
    )

    publication_instance = models.ForeignKey(
        PublicationInstance,
        on_delete=models.CASCADE,
        related_name="appearances",
    )

    page_start = models.CharField(max_length=20, blank=True)
    page_end = models.CharField(max_length=20, blank=True)

    published_title = models.CharField(
        max_length=200,
        blank=True,
        null=True,
    )

    first_appearance = models.BooleanField(
        default=False,
        help_text="Is this the first appearance in any publication?",
    )

    first_primary_collection_appearance = models.BooleanField(
        default=False,
        help_text=(
            "Is this the first appearance in one of Frost's "
            "principal poetry collections?"
        ),
    )

    is_reference_text = models.BooleanField(
        default=False,
        help_text=(
            "Designates the text against which other "
            "appearances of this work are compared."
        ),
    )

    textual_variant = models.BooleanField(
        default=False,
        verbose_name="Contains Textual Variant",
        help_text=(
            "Contains a textual variant from the designated "
            "reference text for this work."
        ),
    )

    appearance_notes = models.TextField(
        blank=True,
        null=True,
    )

    def clean(self):
        super().clean()

        if self.page_end and not self.page_start:
            raise ValidationError({
                "page_start": "An ending page requires a starting page."
            })

    def __str__(self):
        return f"{self.display_title} ({self.publication_instance})"

    @property
    def pagination(self):
        if not self.page_start:
            return ""

        if not self.page_end or self.page_start == self.page_end:
            return f"p. {self.page_start}"

        return f"pp. {self.page_start}–{self.page_end}"

    @property
    def display_title(self):
        return self.published_title or self.work.title

    @property
    def formatted_work_text(self):
        return mark_safe(markdownify(self.work_text or ""))

    def get_absolute_url(self):
        return reverse("appearance_detail", args=[self.pk])
