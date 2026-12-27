from django.shortcuts import render
from django.utils import timezone

from .models import SiteSettings, Highlight
from people.models import Leader, FacultyMember
from academics.models import Course, Subject, Material
from news.models import Notice, Event, GalleryAlbum
from committees.models import Committee


def home(request):
    today = timezone.now().date()
    upcoming_events = Event.objects.filter(is_published=True, date__gte=today).order_by("date")[:4]
    context = {
        "dean": Leader.objects.filter(role="dean").first(),
        "hod": Leader.objects.filter(role="hod").first(),
        "notices": Notice.objects.filter(is_active=True)[:4],
        "events": upcoming_events,
        "highlights": Highlight.objects.all()[:3],
        "featured_courses": Course.objects.filter(is_active=True)[:6],
        "stats": {
            "programmes": Course.objects.filter(is_active=True).count(),
            "faculty": FacultyMember.objects.filter(is_active=True).count(),
            "labs": GalleryAlbum.objects.filter(category="lab").count(),
            "committees": Committee.objects.filter(is_active=True).count(),
            "materials": Material.objects.count(),
        },
    }
    return render(request, "siteconfig/home.html", context)


def about(request):
    settings_obj = SiteSettings.load()
    lab_slides = []
    for album in GalleryAlbum.objects.filter(category="lab").prefetch_related("items"):
        items = [it for it in album.items.all() if it.image]
        if items:
            for it in items:
                lab_slides.append({
                    "image_url": it.image.url,
                    "title": it.caption or album.title,
                    "description": album.description,
                    "album_title": album.title,
                })
        elif album.cover_image:
            lab_slides.append({
                "image_url": album.cover_image.url,
                "title": album.title,
                "description": album.description,
                "album_title": album.title,
            })

    context = {
        "lab_slides": lab_slides,
        "has_research_content": bool(settings_obj.research_achievements_text.strip()),
        "stats": {
            "programmes": Course.objects.filter(is_active=True).count(),
            "subjects": Subject.objects.count(),
            "faculty": FacultyMember.objects.filter(is_active=True).count(),
            "committees": Committee.objects.filter(is_active=True).count(),
        },
    }
    return render(request, "siteconfig/about.html", context)


def custom_404(request, exception):
    return render(request, "404.html", status=404)


def custom_500(request):
    return render(request, "500.html", status=500)
