from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from .models import FacultyMember, Leader


def _avatar_thumb(obj, size=44):
    if obj.photo:
        try:
            return format_html(
                '<img src="{}" alt="" style="width:{}px;height:{}px;border-radius:50%;'
                'object-fit:cover;object-position:top center;border:2px solid #e5b82e;" />',
                obj.photo.url,
                size,
                size,
            )
        except Exception:
            pass
    return format_html(
        '<span style="display:inline-flex;align-items:center;justify-content:center;'
        'width:{}px;height:{}px;border-radius:50%;background:#06234e;color:#e5b82e;'
        'font-weight:700;font-size:12px;">{}</span>',
        size,
        size,
        obj.initials,
    )


@admin.register(Leader)
class LeaderAdmin(admin.ModelAdmin):
    list_display = ("avatar", "name", "role_badge", "designation", "experience_years", "order")
    list_display_links = ("avatar", "name")
    list_filter = ("role",)
    search_fields = ("name", "designation", "qualification")
    ordering = ("order", "id")
    readonly_fields = ("photo_preview",)
    fieldsets = (
        ("Identity", {
            "fields": ("role", "name", "designation", ("qualification", "experience_years"), "order"),
        }),
        ("Portrait", {
            "fields": ("photo", "photo_preview"),
        }),
        ("Messages & Bio", {
            "fields": ("message", "bio"),
        }),
        ("Contact & Social", {
            "fields": ("email", "linkedin_url"),
        }),
    )

    @admin.display(description="Photo")
    def avatar(self, obj):
        return _avatar_thumb(obj, size=42)

    @admin.display(description="Current Photo")
    def photo_preview(self, obj):
        return _avatar_thumb(obj, size=110)

    @admin.display(description="Role")
    def role_badge(self, obj):
        cls = "soet-adm-pill-navy" if obj.role == "dean" else "soet-adm-pill-gold"
        return format_html('<span class="soet-adm-pill {}">{}</span>', cls, obj.get_role_display())


@admin.action(description="Mark selected faculty as Active (visible on site)")
def make_faculty_active(modeladmin, request, queryset):
    queryset.update(is_active=True)


@admin.action(description="Mark selected faculty as Hidden")
def make_faculty_inactive(modeladmin, request, queryset):
    queryset.update(is_active=False)


@admin.register(FacultyMember)
class FacultyMemberAdmin(admin.ModelAdmin):
    list_display = ("avatar", "name", "designation", "specialization_badge", "has_photo", "is_active", "order")
    list_display_links = ("avatar", "name")
    list_editable = ("order", "is_active")
    list_filter = ("is_active", "designation", "specialization")
    search_fields = ("name", "designation", "specialization", "qualification", "email")
    actions = (make_faculty_active, make_faculty_inactive)
    ordering = ("order", "name")
    list_per_page = 25
    readonly_fields = ("photo_preview",)
    fieldsets = (
        ("Faculty Profile", {
            "fields": ("name", "designation", "qualification", "specialization", "bio"),
        }),
        ("Photo", {
            "fields": ("photo", "photo_preview"),
        }),
        ("Contact & Visibility", {
            "fields": (("email", "linkedin_url"), ("is_active", "order")),
        }),
    )

    @admin.display(description="")
    def avatar(self, obj):
        return _avatar_thumb(obj, size=38)

    @admin.display(description="Current Photo")
    def photo_preview(self, obj):
        return _avatar_thumb(obj, size=96)

    @admin.display(description="Specialization")
    def specialization_badge(self, obj):
        if obj.specialization:
            return format_html('<span class="soet-adm-pill soet-adm-pill-soft">{}</span>', obj.specialization)
        return mark_safe('<span class="soet-adm-muted">—</span>')

    @admin.display(description="Photo?", boolean=True)
    def has_photo(self, obj):
        return bool(obj.photo)
