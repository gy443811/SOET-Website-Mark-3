from django.contrib import admin
from django.db.models import Count
from django.urls import reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from .models import Course, Material, Subject


class SubjectInline(admin.TabularInline):
    model = Subject
    extra = 1
    fields = ("semester", "code", "name", "credits", "order")
    show_change_link = True


class MaterialInline(admin.TabularInline):
    model = Material
    extra = 1
    fields = ("material_type", "title", "file", "file_info")
    readonly_fields = ("file_info",)

    @admin.display(description="Current File")
    def file_info(self, obj):
        if obj.pk and obj.file:
            return format_html(
                '<a href="{}" target="_blank" class="soet-adm-pill soet-adm-pill-soft">{} ↗</a> {}',
                obj.file.url,
                obj.file_ext,
                obj.file_size_display,
            )
        return "—"


@admin.action(description="Activate selected programmes")
def activate_courses(modeladmin, request, queryset):
    queryset.update(is_active=True)


@admin.action(description="Hide selected programmes")
def deactivate_courses(modeladmin, request, queryset):
    queryset.update(is_active=False)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code_badge", "name", "degree_type", "duration_semesters", "subject_total", "is_active", "order")
    list_display_links = ("code_badge", "name")
    list_editable = ("order", "is_active")
    list_filter = ("degree_type", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "code", "full_name")
    actions = (activate_courses, deactivate_courses)
    inlines = [SubjectInline]
    ordering = ("order", "name")
    fieldsets = (
        ("Programme Details", {
            "fields": (("name", "code"), "slug", "full_name", ("degree_type", "duration_semesters"), "description"),
        }),
        ("Display Settings", {
            "fields": (("is_active", "order"),),
        }),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_subject_count=Count("subjects"))

    @admin.display(description="Code")
    def code_badge(self, obj):
        if obj.code:
            return format_html('<span class="soet-adm-pill soet-adm-pill-navy">{}</span>', obj.code)
        return "—"

    @admin.display(description="Subjects", ordering="_subject_count")
    def subject_total(self, obj):
        url = reverse("admin:academics_subject_changelist") + f"?course__id__exact={obj.pk}"
        return format_html('<a href="{}" class="soet-adm-pill soet-adm-pill-gold">{} subject(s)</a>', url, obj._subject_count)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "course", "semester", "credits", "material_total", "order")
    list_filter = ("course", "semester")
    search_fields = ("name", "code", "course__name")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [MaterialInline]
    list_editable = ("order",)
    list_per_page = 30
    ordering = ("course", "semester", "order", "name")

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("course").annotate(_mat_count=Count("materials"))

    @admin.display(description="Materials", ordering="_mat_count")
    def material_total(self, obj):
        if obj._mat_count:
            url = reverse("admin:academics_material_changelist") + f"?subject__id__exact={obj.pk}"
            return format_html('<a href="{}" class="soet-adm-pill soet-adm-pill-green">{} file(s)</a>', url, obj._mat_count)
        return mark_safe('<span class="soet-adm-muted">0 files</span>')


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ("title", "type_badge", "subject", "file_download", "uploaded_at")
    list_filter = ("material_type", "subject__course", "subject__semester")
    search_fields = ("title", "subject__name", "subject__code")
    autocomplete_fields = ("subject",)
    list_per_page = 30

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("subject", "subject__course")

    @admin.display(description="Type")
    def type_badge(self, obj):
        styles = {
            "notes": "soet-adm-pill-navy",
            "syllabus": "soet-adm-pill-gold",
            "pyq": "soet-adm-pill-green",
        }
        return format_html(
            '<span class="soet-adm-pill {}">{}</span>',
            styles.get(obj.material_type, "soet-adm-pill-soft"),
            obj.get_material_type_display(),
        )

    @admin.display(description="File")
    def file_download(self, obj):
        if obj.file:
            return format_html(
                '<a href="{}" target="_blank" class="soet-adm-pill soet-adm-pill-soft">{} ↗</a> {}',
                obj.file.url,
                obj.file_ext,
                obj.file_size_display,
            )
        return "—"
