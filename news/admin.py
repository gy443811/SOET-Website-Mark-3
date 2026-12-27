from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from .models import Event, GalleryAlbum, GalleryItem, Notice


def _thumb(field_file, w=72, h=46):
    if field_file:
        try:
            return format_html(
                '<img src="{}" alt="" style="width:{}px;height:{}px;object-fit:cover;'
                'border-radius:6px;border:1px solid #d9e1ec;" />',
                field_file.url,
                w,
                h,
            )
        except Exception:
            pass
    return mark_safe('<span class="soet-adm-muted">—</span>')


@admin.action(description="Mark selected notices as Active")
def activate_notices(modeladmin, request, queryset):
    queryset.update(is_active=True)


@admin.action(description="Hide selected notices")
def deactivate_notices(modeladmin, request, queryset):
    queryset.update(is_active=False)


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ("title", "category_badge", "issued_by", "date", "attachment_badge", "is_active")
    list_editable = ("is_active",)
    list_filter = ("category", "is_active", "issued_by")
    search_fields = ("title", "issued_by", "summary")
    date_hierarchy = "date"
    actions = (activate_notices, deactivate_notices)
    list_per_page = 25
    fieldsets = (
        ("Notice Details", {
            "fields": ("title", ("category", "issued_by", "date"), "summary"),
        }),
        ("Attachment (PDF or Image)", {
            "fields": ("pdf", "image"),
        }),
        ("Visibility", {
            "fields": ("is_active",),
        }),
    )

    @admin.display(description="Category")
    def category_badge(self, obj):
        return format_html('<span class="soet-adm-pill soet-adm-pill-soft">{}</span>', obj.get_category_display())

    @admin.display(description="File")
    def attachment_badge(self, obj):
        if obj.pdf:
            return format_html(
                '<a href="{}" target="_blank" class="soet-adm-pill soet-adm-pill-navy">PDF ↗</a> {}',
                obj.pdf.url,
                obj.file_size_display,
            )
        if obj.image:
            return format_html(
                '<a href="{}" target="_blank" class="soet-adm-pill soet-adm-pill-gold">IMG ↗</a>',
                obj.image.url,
            )
        return mark_safe('<span class="soet-adm-muted">None</span>')


@admin.action(description="Publish selected events")
def publish_events(modeladmin, request, queryset):
    queryset.update(is_published=True)


@admin.action(description="Unpublish selected events")
def unpublish_events(modeladmin, request, queryset):
    queryset.update(is_published=False)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("thumb", "title", "category", "date", "location", "status_badge", "is_published")
    list_display_links = ("thumb", "title")
    list_editable = ("is_published",)
    list_filter = ("is_published", "date")
    search_fields = ("title", "category", "location", "description")
    date_hierarchy = "date"
    actions = (publish_events, unpublish_events)
    readonly_fields = ("image_preview",)
    fieldsets = (
        ("Event Details", {
            "fields": ("title", "category", "description"),
        }),
        ("Schedule & Venue", {
            "fields": (("date", "time_label"), "location", "registration_url"),
        }),
        ("Poster / Cover Photo", {
            "fields": ("image", "image_preview"),
        }),
        ("Visibility", {
            "fields": ("is_published",),
        }),
    )

    @admin.display(description="Image")
    def thumb(self, obj):
        return _thumb(obj.image)

    @admin.display(description="Current Image")
    def image_preview(self, obj):
        return _thumb(obj.image, w=260, h=150)

    @admin.display(description="Status")
    def status_badge(self, obj):
        if obj.is_upcoming:
            return mark_safe('<span class="soet-adm-pill soet-adm-pill-green">Upcoming</span>')
        return mark_safe('<span class="soet-adm-pill soet-adm-pill-soft">Past</span>')


class GalleryItemInline(admin.TabularInline):
    model = GalleryItem
    extra = 1
    fields = ("preview", "image", "video", "caption", "order")
    readonly_fields = ("preview",)

    @admin.display(description="Preview")
    def preview(self, obj):
        if obj.pk and obj.image:
            return _thumb(obj.image, w=68, h=42)
        if obj.pk and obj.video:
            return mark_safe('<span class="soet-adm-pill soet-adm-pill-navy">VIDEO</span>')
        return "—"


@admin.register(GalleryAlbum)
class GalleryAlbumAdmin(admin.ModelAdmin):
    list_display = ("thumb", "title", "category_badge", "item_total", "date", "order")
    list_display_links = ("thumb", "title")
    list_editable = ("order",)
    list_filter = ("category",)
    search_fields = ("title", "description")
    inlines = [GalleryItemInline]
    readonly_fields = ("cover_preview",)
    fieldsets = (
        ("Album Details", {
            "fields": ("title", "category", "description", ("date", "order")),
        }),
        ("Cover Image", {
            "fields": ("cover_image", "cover_preview"),
        }),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_item_count=Count("items"))

    @admin.display(description="Cover")
    def thumb(self, obj):
        return _thumb(obj.cover_image)

    @admin.display(description="Current Cover")
    def cover_preview(self, obj):
        return _thumb(obj.cover_image, w=240, h=140)

    @admin.display(description="Category")
    def category_badge(self, obj):
        return format_html('<span class="soet-adm-pill soet-adm-pill-gold">{}</span>', obj.get_category_display())

    @admin.display(description="Items", ordering="_item_count")
    def item_total(self, obj):
        return format_html('<span class="soet-adm-pill soet-adm-pill-navy">{} item(s)</span>', obj._item_count)


@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ("preview", "caption_label", "album", "media_type", "order")
    list_display_links = ("preview", "caption_label")
    list_editable = ("order",)
    list_filter = ("album", "album__category")
    search_fields = ("caption", "album__title")
    list_per_page = 30

    @admin.display(description="Preview")
    def preview(self, obj):
        if obj.image:
            return _thumb(obj.image)
        if obj.video:
            return mark_safe('<span class="soet-adm-pill soet-adm-pill-navy">VIDEO</span>')
        return "—"

    @admin.display(description="Caption")
    def caption_label(self, obj):
        return obj.caption or f"Item #{obj.pk}"

    @admin.display(description="Type")
    def media_type(self, obj):
        if obj.video and not obj.image:
            return mark_safe('<span class="soet-adm-pill soet-adm-pill-navy">Video</span>')
        return mark_safe('<span class="soet-adm-pill soet-adm-pill-soft">Image</span>')
