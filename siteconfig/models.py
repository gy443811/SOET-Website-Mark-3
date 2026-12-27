from django.db import models

from .image_utils import format_file_size, optimize_image_field


class SiteSettings(models.Model):
    """Singleton: one row holds every site-wide setting an admin can edit."""

    # Branding
    university_name = models.CharField(max_length=150, default="Sanskaram University")
    school_name = models.CharField(max_length=150, default="School of Engineering & Technology")
    logo = models.ImageField(
        upload_to="branding/",
        blank=True,
        null=True,
        help_text="University crest / logo shown top-left on every page.",
    )
    powered_by_text = models.CharField(max_length=80, default="Powered by")
    powered_by_name = models.CharField(max_length=80, default="Tech Raftaar")
    powered_by_logo = models.ImageField(upload_to="branding/", blank=True, null=True)
    tagline = models.CharField(max_length=200, default="Shaping Engineers, Advancing Innovations.")

    # Home hero
    hero_image = models.ImageField(upload_to="hero/", blank=True, null=True)
    hero_title = models.CharField(max_length=150, default="Engineering and Technology")
    hero_subtitle = models.CharField(max_length=250, default="Shaping Engineers, Advancing Innovations.")

    # Home / About — About the Department
    about_short_text = models.TextField(
        default=(
            "The School of Engineering & Technology at Sanskaram University is committed to "
            "academic excellence, innovation, and research-driven learning."
        ),
        help_text="Short version shown on the Home page.",
    )
    about_full_text = models.TextField(
        default=(
            "The School of Engineering & Technology (SOET) at Sanskaram University is committed to "
            "fostering academic excellence, innovation, and industry-oriented technical education."
        ),
        help_text="Full version shown on the About page.",
    )
    about_image = models.ImageField(upload_to="about/", blank=True, null=True)
    vision_text = models.TextField(blank=True, default="")
    mission_text = models.TextField(blank=True, default="")

    # Research & Achievements (About page) — optional
    research_achievements_text = models.TextField(
        blank=True,
        default="",
        help_text="Leave blank to show a 'Coming soon' placeholder on the About page.",
    )

    # Academic calendar & optional external links
    academic_calendar_pdf = models.FileField(upload_to="documents/", blank=True, null=True)
    admissions_url = models.URLField(
        blank=True,
        default="",
        help_text="Optional external link to the university admissions / enquiry portal.",
    )
    campus_map_url = models.URLField(
        blank=True,
        default="",
        help_text="Optional Google Maps link for the campus address.",
    )

    # Social links (footer)
    facebook_url = models.URLField(blank=True, default="")
    instagram_url = models.URLField(blank=True, default="")
    linkedin_url = models.URLField(blank=True, default="")
    youtube_url = models.URLField(blank=True, default="")

    # Contact / footer
    address = models.CharField(
        max_length=255, default="VPO-Kheri-Taluka Patauda, Jhajjar, Haryana, 124108"
    )
    phone_primary = models.CharField(max_length=30, default="+91 7056999201")
    phone_secondary = models.CharField(max_length=30, blank=True, default="+91 7056999202")
    email = models.EmailField(default="info@sanskaramuniversity.ac.in")
    footer_note = models.CharField(
        max_length=200, default="Developed & Maintained by SOET Tech Raftaar"
    )

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return "Site Settings"

    @property
    def calendar_size(self):
        return format_file_size(self.academic_calendar_pdf)

    def save(self, *args, **kwargs):
        self.pk = 1
        optimize_image_field(self.logo, max_size=(400, 400), quality=92)
        optimize_image_field(self.powered_by_logo, max_size=(300, 300), quality=90)
        optimize_image_field(self.hero_image, max_size=(1920, 1080), quality=86)
        optimize_image_field(self.about_image, max_size=(1200, 900), quality=86)
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # prevent deleting the singleton

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Highlight(models.Model):
    """'Department Highlights' cards on the Home page (Modern Labs, Student Projects, Achievements...)."""

    title = models.CharField(max_length=120)
    description = models.CharField(max_length=300)
    image = models.ImageField(upload_to="highlights/", blank=True, null=True)
    link_url = models.CharField(
        max_length=200,
        blank=True,
        default="",
        help_text="Optional URL for an 'Explore' link, e.g. /news/#gallery",
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Department Highlight"
        verbose_name_plural = "Department Highlights"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        optimize_image_field(self.image, max_size=(1200, 800), quality=86)
        super().save(*args, **kwargs)
