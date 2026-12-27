from django.db import models
from django.utils import timezone

from siteconfig.image_utils import format_file_size, optimize_image_field


class Notice(models.Model):
    CATEGORY_CHOICES = [
        ("general", "General"),
        ("exam", "Examination"),
        ("academic", "Academic"),
        ("workshop", "Workshop / Event"),
        ("placement", "Placement"),
    ]

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="general")
    issued_by = models.CharField(max_length=120, help_text="e.g. Examination Cell, Academic Office")
    date = models.DateField(default=timezone.now, help_text="Date to display on the notice.")
    summary = models.TextField(blank=True, default="", help_text="Optional short summary shown beneath the title.")
    pdf = models.FileField(upload_to="news/notices/", blank=True, null=True)
    image = models.ImageField(
        upload_to="news/notices/",
        blank=True,
        null=True,
        help_text="Optional, if the notice is better shown as an image.",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-date", "-id"]
        verbose_name = "Official Notice"
        verbose_name_plural = "Official Notices"

    def __str__(self):
        return self.title

    @property
    def file_size_display(self):
        return format_file_size(self.pdf or self.image)

    def save(self, *args, **kwargs):
        optimize_image_field(self.image, max_size=(1400, 1800), quality=86)
        super().save(*args, **kwargs)


class Event(models.Model):
    title = models.CharField(max_length=200)
    category = models.CharField(
        max_length=120,
        blank=True,
        default="",
        help_text="e.g. Annual Technical Symposium, Industry Expert Talk",
    )
    date = models.DateField()
    time_label = models.CharField(
        max_length=60,
        blank=True,
        default="",
        help_text="e.g. 09:30 AM Onwards",
    )
    location = models.CharField(max_length=150, blank=True, default="")
    image = models.ImageField(upload_to="news/events/", blank=True, null=True)
    description = models.TextField(blank=True, default="")
    registration_url = models.URLField(blank=True, default="", help_text="Optional link to event registration form.")
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["date", "id"]
        verbose_name = "Event"
        verbose_name_plural = "Events"

    def __str__(self):
        return self.title

    @property
    def is_upcoming(self):
        if not self.date:
            return False
        return self.date >= timezone.now().date()

    def save(self, *args, **kwargs):
        optimize_image_field(self.image, max_size=(1400, 900), quality=86)
        super().save(*args, **kwargs)


class GalleryAlbum(models.Model):
    CATEGORY_CHOICES = [
        ("event", "Event"),
        ("lab", "Lab / Infrastructure"),
        ("research", "Research"),
        ("project", "Student Project"),
    ]

    title = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="event")
    description = models.CharField(max_length=250, blank=True, default="")
    cover_image = models.ImageField(upload_to="news/gallery/covers/", blank=True, null=True)
    date = models.DateField(blank=True, null=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-date", "id"]
        verbose_name = "Gallery Album"
        verbose_name_plural = "Gallery Albums"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        optimize_image_field(self.cover_image, max_size=(1400, 1000), quality=86)
        super().save(*args, **kwargs)


class GalleryItem(models.Model):
    album = models.ForeignKey(GalleryAlbum, related_name="items", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="news/gallery/items/", blank=True, null=True)
    video = models.FileField(
        upload_to="news/gallery/items/",
        blank=True,
        null=True,
        help_text="Optional video upload instead of an image.",
    )
    caption = models.CharField(max_length=200, blank=True, default="")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Gallery Media Item"
        verbose_name_plural = "Gallery Media Items"

    def __str__(self):
        return self.caption or f"Item #{self.pk}"

    @property
    def is_video(self):
        return bool(self.video) and not bool(self.image)

    def save(self, *args, **kwargs):
        optimize_image_field(self.image, max_size=(1600, 1200), quality=86)
        super().save(*args, **kwargs)
