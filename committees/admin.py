from django.contrib import admin
from django.db.models import Count
from django.urls import reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from .models import Committee, CommitteeMember


class CommitteeMemberInline(admin.TabularInline):
    model = CommitteeMember
    extra = 1
    fields = ("name", "role", "designation", "order")


@admin.action(description="Activate selected committees")
def activate_committees(modeladmin, request, queryset):
    queryset.update(is_active=True)


@admin.action(description="Hide selected committees")
def deactivate_committees(modeladmin, request, queryset):
    queryset.update(is_active=False)


@admin.register(Committee)
class CommitteeAdmin(admin.ModelAdmin):
    list_display = ("name", "member_total", "purpose_status", "is_active", "order")
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "purpose")
    prepopulated_fields = {"slug": ("name",)}
    actions = (activate_committees, deactivate_committees)
    inlines = [CommitteeMemberInline]
    ordering = ("order", "name")

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_member_count=Count("members"))

    @admin.display(description="Members", ordering="_member_count")
    def member_total(self, obj):
        url = reverse("admin:committees_committeemember_changelist") + f"?committee__id__exact={obj.pk}"
        return format_html('<a href="{}" class="soet-adm-pill soet-adm-pill-navy">{} member(s)</a>', url, obj._member_count)

    @admin.display(description="Purpose")
    def purpose_status(self, obj):
        if obj.purpose and obj.purpose.strip():
            return mark_safe('<span class="soet-adm-pill soet-adm-pill-green">Written</span>')
        return mark_safe('<span class="soet-adm-pill soet-adm-pill-gold">Pending</span>')


@admin.register(CommitteeMember)
class CommitteeMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "committee", "role_badge", "designation", "order")
    list_editable = ("order",)
    list_filter = ("committee", "role")
    search_fields = ("name", "designation", "committee__name")
    list_per_page = 30

    @admin.display(description="Role")
    def role_badge(self, obj):
        cls = "soet-adm-pill-navy" if obj.role == "coordinator" else "soet-adm-pill-gold"
        return format_html('<span class="soet-adm-pill {}">{}</span>', cls, obj.get_role_display())
