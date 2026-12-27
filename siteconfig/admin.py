from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from .models import Highlight, SiteSettings


def _img_preview(field_file, width=180, height=110, radius=8):
    if not field_file:
        return mark_safe('<span class="soet-adm-muted">No image uploaded</span>')
    try:
        return format_html(
            '<img src="{}" alt="" style="width:{}px;height:{}px;object-fit:cover;'
            'border-radius:{}px;border:1px solid #d9e1ec;background:#f4f7fb;" />',
            field_file.url,
            width,
            height,
            radius,
        )
    except Exception:
        return mark_safe('<span class="soet-adm-muted">Unavailable</span>')


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    readonly_fields = (
        "logo_preview",
        "powered_by_logo_preview",
        "hero_image_preview",
        "about_image_preview",
        "calendar_link",
    )
    fieldsets = (
        ("Branding & Identity", {
            "fields": (
                ("university_name", "school_name"),
                ("logo", "logo_preview"),
                ("powered_by_text", "powered_by_name"),
                ("powered_by_logo", "powered_by_logo_preview"),
                "tagline",
            ),
        }),
        ("Home Page — Hero Banner", {
            "fields": (
                "hero_title",
                "hero_subtitle",
                ("hero_image", "hero_image_preview"),
            ),
            "description": "High-resolution landscape photo (1600×900+ recommended). Automatically optimized with Pillow.",
        }),
        ("About the Department", {
            "fields": (
                "about_short_text",
                "about_full_text",
                ("about_image", "about_image_preview"),
                "vision_text",
                "mission_text",
            ),
        }),
        ("Research & Achievements (About Page)", {
            "fields": ("research_achievements_text",),
            "description": (
                "Leave blank while this section is undecided — the website displays a clean "
                "'Coming Soon' card automatically."
            ),
        }),
        ("Documents & External Links", {
            "fields": (
                ("academic_calendar_pdf", "calendar_link"),
                ("admissions_url", "campus_map_url"),
            ),
        }),
        ("Social Media Links (Footer)", {
            "fields": (
                ("facebook_url", "instagram_url"),
                ("linkedin_url", "youtube_url"),
            ),
            "classes": ("collapse",),
        }),
        ("Contact Details (Shown in Every Footer)", {
            "fields": (
                "address",
                ("phone_primary", "phone_secondary"),
                "email",
                "footer_note",
            ),
        }),
    )

    @admin.display(description="Current Logo")
    def logo_preview(self, obj):
        return _img_preview(obj.logo, width=64, height=64, radius=8)

    @admin.display(description="Current Badge Logo")
    def powered_by_logo_preview(self, obj):
        return _img_preview(obj.powered_by_logo, width=56, height=56, radius=28)

    @admin.display(description="Current Hero Preview")
    def hero_image_preview(self, obj):
        return _img_preview(obj.hero_image, width=280, height=130, radius=8)

    @admin.display(description="Current About Photo")
    def about_image_preview(self, obj):
        return _img_preview(obj.about_image, width=200, height=130, radius=8)

    @admin.display(description="Current PDF")
    def calendar_link(self, obj):
        if obj.academic_calendar_pdf:
            return format_html(
                '<a href="{}" target="_blank" class="soet-adm-pill soet-adm-pill-navy">View PDF ↗</a>'
                ' <span class="soet-adm-muted">{}</span>',
                obj.academic_calendar_pdf.url,
                obj.calendar_size,
            )
        return mark_safe('<span class="soet-adm-muted">No calendar uploaded</span>')

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = SiteSettings.load()
        return redirect(reverse("admin:siteconfig_sitesettings_change", args=[obj.pk]))


@admin.register(Highlight)
class HighlightAdmin(admin.ModelAdmin):
    list_display = ("thumb", "title", "link_url", "order")
    list_display_links = ("thumb", "title")
    list_editable = ("order",)
    search_fields = ("title", "description")
    ordering = ("order", "id")
    readonly_fields = ("image_preview",)
    fieldsets = (
        ("Highlight Card", {
            "fields": ("title", "description", "link_url", "order"),
        }),
        ("Image", {
            "fields": ("image", "image_preview"),
        }),
    )

    @admin.display(description="Preview")
    def thumb(self, obj):
        return _img_preview(obj.image, width=72, height=44, radius=6)

    @admin.display(description="Current Image")
    def image_preview(self, obj):
        return _img_preview(obj.image, width=240, height=140, radius=8)
