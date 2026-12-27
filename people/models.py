from django.db import models

from siteconfig.image_utils import optimize_image_field


def _compute_initials(full_name: str) -> str:
    """Build clean 2-letter initials ignoring academic honorifics."""
    honorifics = {"prof.", "prof", "dr.", "dr", "mr.", "mr", "ms.", "ms", "mrs.", "mrs", "shri", "er.", "er"}
    parts = [p for p in (full_name or "").replace("(", " ").replace(")", " ").split() if p.lower() not in honorifics]
    if not parts:
        return "SO"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return f"{parts[0][0]}{parts[-1][0]}".upper()


class Leader(models.Model):
    """Dean / Head of Department — shown on Home (message) and People (profile)."""

    ROLE_CHOICES = [
        ("dean", "Dean"),
        ("hod", "Head of Department"),
    ]

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, unique=True)
    name = models.CharField(max_length=120)
    designation = models.CharField(
        max_length=150,
        help_text="e.g. Dean, School of Engineering & Technology",
    )
    qualification = models.CharField(max_length=120, blank=True, default="", help_text="e.g. Ph.D. (AI & ML)")
    experience_years = models.CharField(max_length=40, blank=True, default="", help_text="e.g. 21+ Years")
    email = models.EmailField(blank=True, default="")
    photo = models.ImageField(upload_to="people/leaders/", blank=True, null=True)
    message = models.TextField(
        blank=True,
        default="",
        help_text="Short quote shown in 'Message from the Dean / HOD' on the Home page.",
    )
    bio = models.TextField(blank=True, default="", help_text="Full biography for the People page.")
    linkedin_url = models.URLField(blank=True, default="")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "School Leader"
        verbose_name_plural = "Leadership (Dean & HOD)"

    def __str__(self):
        return f"{self.name} ({self.get_role_display()})"

    @property
    def initials(self):
        return _compute_initials(self.name)

    def save(self, *args, **kwargs):
        optimize_image_field(self.photo, max_size=(800, 800), quality=88)
        super().save(*args, **kwargs)


class FacultyMember(models.Model):
    name = models.CharField(max_length=120)
    designation = models.CharField(max_length=120, default="Assistant Professor")
    qualification = models.CharField(max_length=120, blank=True, default="", help_text="e.g. M.Tech, Ph.D.")
    specialization = models.CharField(
        max_length=150,
        blank=True,
        default="",
        help_text="Used by the specialization filter on the People page.",
    )
    email = models.EmailField(blank=True, default="")
    photo = models.ImageField(upload_to="people/faculty/", blank=True, null=True)
    bio = models.TextField(blank=True, default="")
    linkedin_url = models.URLField(blank=True, default="")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Faculty Member"
        verbose_name_plural = "Faculty Directory"

    def __str__(self):
        return self.name

    @property
    def initials(self):
        return _compute_initials(self.name)

    def save(self, *args, **kwargs):
        optimize_image_field(self.photo, max_size=(600, 600), quality=88)
        super().save(*args, **kwargs)
