from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from siteconfig.models import SiteSettings, Highlight
from siteconfig.management.commands.seed_data import BLANK_PDF

HIGHLIGHT_LINKS = {
    "Modern Laboratories": "/about/#labs",
    "Student Projects": "/news/#gallery",
    "Achievements": "/about/#research",
}


class Command(BaseCommand):
    help = "Fills in a couple of fields that were missing after the first seed, without touching anything you've already edited."

    def handle(self, *args, **options):
        s = SiteSettings.load()
        if not s.academic_calendar_pdf:
            s.academic_calendar_pdf.save(
                "academic-calendar-2026.pdf", ContentFile(BLANK_PDF), save=False)
            s.save()
            self.stdout.write(self.style.SUCCESS(
                "Added a placeholder Academic Calendar PDF — replace it from Admin > Site Settings."))
        else:
            self.stdout.write("Academic calendar already set, skipped.")

        updated = 0
        for h in Highlight.objects.all():
            if not h.link_url and h.title in HIGHLIGHT_LINKS:
                h.link_url = HIGHLIGHT_LINKS[h.title]
                h.save(update_fields=["link_url"])
                updated += 1
        self.stdout.write(self.style.SUCCESS(f"Set link_url on {updated} highlight(s)."))
