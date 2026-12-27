from django import template
from django.urls import reverse
from django.utils import timezone

register = template.Library()

APP_SORT_ORDER = {
    "siteconfig": 1,
    "academics": 2,
    "people": 3,
    "news": 4,
    "committees": 5,
    "auth": 6,
}

APP_ICONS = {
    "siteconfig": "🏛️",
    "academics": "🎓",
    "people": "👥",
    "news": "📰",
    "committees": "⚖️",
    "auth": "🔐",
}

APP_DESCRIPTIONS = {
    "siteconfig": "Brand identity, hero banner, About copy, calendar & footer contact info.",
    "academics": "Programmes, semester subjects, Notes, Syllabus & Previous Year Papers.",
    "people": "School Dean, HOD profile & searchable Faculty Directory.",
    "news": "Official circulars, upcoming events, and photo/video gallery albums.",
    "committees": "Governance committees, statutory cells & student/faculty teams.",
    "auth": "Admin accounts, staff permissions & access groups.",
}


@register.simple_tag
def soet_admin_stats():
    from academics.models import Course, Material, Subject
    from committees.models import Committee, CommitteeMember
    from news.models import Event, GalleryAlbum, Notice
    from people.models import FacultyMember, Leader
    from siteconfig.models import SiteSettings

    today = timezone.now().date()
    site = SiteSettings.load()

    courses_count = Course.objects.filter(is_active=True).count()
    subjects_count = Subject.objects.count()
    materials_count = Material.objects.count()
    faculty_count = FacultyMember.objects.filter(is_active=True).count()
    notices_count = Notice.objects.filter(is_active=True).count()
    upcoming_events = Event.objects.filter(is_published=True, date__gte=today).count()
    albums_count = GalleryAlbum.objects.count()
    committees_count = Committee.objects.filter(is_active=True).count()

    # Dynamic checklist of pending/placeholder content for easy admin maintenance
    alerts = []
    if not site.research_achievements_text.strip():
        alerts.append({
            "label": "Research & Achievements section is blank (showing 'Coming Soon')",
            "url": reverse("admin:siteconfig_sitesettings_change", args=[site.pk]),
            "level": "info",
        })
    hod = Leader.objects.filter(role="hod").first()
    if hod and not hod.photo:
        alerts.append({
            "label": f"HOD ({hod.name}) has no profile photo uploaded yet",
            "url": reverse("admin:people_leader_change", args=[hod.pk]),
            "level": "warn",
        })
    missing_faculty_photos = FacultyMember.objects.filter(is_active=True, photo="").count()
    if missing_faculty_photos:
        alerts.append({
            "label": f"{missing_faculty_photos} faculty member(s) are using initials avatars (no photo uploaded)",
            "url": reverse("admin:people_facultymember_changelist"),
            "level": "info",
        })
    missing_spec = FacultyMember.objects.filter(is_active=True, specialization="").count()
    if missing_spec:
        alerts.append({
            "label": f"{missing_spec} faculty member(s) have no specialization set (needed for directory filter)",
            "url": reverse("admin:people_facultymember_changelist"),
            "level": "info",
        })
    placeholder_members = CommitteeMember.objects.filter(name__iexact="Name").count() + CommitteeMember.objects.filter(designation__icontains="To be updated").count()
    if placeholder_members:
        alerts.append({
            "label": "Committee members still contain placeholder entries — replace with real names",
            "url": reverse("admin:committees_committeemember_changelist"),
            "level": "warn",
        })
    pending_purposes = Committee.objects.filter(is_active=True, purpose="").count()
    if pending_purposes:
        alerts.append({
            "label": f"{pending_purposes} committee(s) need Purpose & Responsibilities text",
            "url": reverse("admin:committees_committee_changelist"),
            "level": "warn",
        })

    cards = [
        {"title": "Programmes", "value": courses_count, "sub": f"{subjects_count} subjects · {materials_count} files", "url": reverse("admin:academics_course_changelist"), "accent": "navy"},
        {"title": "Faculty", "value": faculty_count, "sub": f"{Leader.objects.count()} leaders", "url": reverse("admin:people_facultymember_changelist"), "accent": "gold"},
        {"title": "Active Notices", "value": notices_count, "sub": "Circulars & schedules", "url": reverse("admin:news_notice_changelist"), "accent": "navy"},
        {"title": "Upcoming Events", "value": upcoming_events, "sub": f"{albums_count} gallery albums", "url": reverse("admin:news_event_changelist"), "accent": "green"},
        {"title": "Committees", "value": committees_count, "sub": f"{CommitteeMember.objects.count()} members", "url": reverse("admin:committees_committee_changelist"), "accent": "navy"},
    ]

    quick_actions = [
        {"label": "Edit Site Settings", "url": reverse("admin:siteconfig_sitesettings_change", args=[site.pk]), "icon": "⚙️"},
        {"label": "Post Notice", "url": reverse("admin:news_notice_add"), "icon": "📄"},
        {"label": "Add Event", "url": reverse("admin:news_event_add"), "icon": "📅"},
        {"label": "Add Faculty", "url": reverse("admin:people_facultymember_add"), "icon": "👤"},
        {"label": "Upload Material", "url": reverse("admin:academics_material_add"), "icon": "📚"},
        {"label": "New Gallery Album", "url": reverse("admin:news_galleryalbum_add"), "icon": "🖼️"},
    ]

    return {
        "cards": cards,
        "quick_actions": quick_actions,
        "alerts": alerts,
    }


@register.filter
def sort_admin_apps(app_list):
    if not app_list:
        return []
    enriched = []
    for app in app_list:
        label = app.get("app_label", "")
        copy = dict(app)
        copy["sort_order"] = APP_SORT_ORDER.get(label, 99)
        copy["icon"] = APP_ICONS.get(label, "📁")
        copy["description"] = APP_DESCRIPTIONS.get(label, "")
        enriched.append(copy)
    return sorted(enriched, key=lambda a: (a["sort_order"], a.get("name", "")))
