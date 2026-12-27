from django.shortcuts import render
from django.utils import timezone

from .models import Notice, Event, GalleryAlbum


def news_list(request):
    today = timezone.now().date()
    notices = Notice.objects.filter(is_active=True)
    notice_categories = sorted(
        {(n.category, n.get_category_display()) for n in notices},
        key=lambda x: x[1],
    )
    upcoming_events = Event.objects.filter(is_published=True, date__gte=today).order_by("date")
    past_events = Event.objects.filter(is_published=True, date__lt=today).order_by("-date")[:6]

    albums = []
    album_categories_set = set()
    for album in GalleryAlbum.objects.prefetch_related("items"):
        media_items = []
        cover_url = album.cover_image.url if album.cover_image else None
        for item in album.items.all():
            if item.image:
                media_items.append({
                    "type": "image",
                    "url": item.image.url,
                    "caption": item.caption or album.title,
                })
                if not cover_url:
                    cover_url = item.image.url
            elif item.video:
                media_items.append({
                    "type": "video",
                    "url": item.video.url,
                    "caption": item.caption or album.title,
                })

        if not media_items and cover_url:
            media_items.append({
                "type": "image",
                "url": cover_url,
                "caption": album.title,
            })

        if not media_items:
            continue  # nothing renderable yet

        # Ensure album appears with a valid cover (video-only albums still list nicely)
        has_image_cover = bool(cover_url)
        first_video = next((m["url"] for m in media_items if m["type"] == "video"), None)
        album_categories_set.add((album.category, album.get_category_display()))
        albums.append({
            "obj": album,
            "cover_url": cover_url,
            "has_image_cover": has_image_cover,
            "first_video_url": first_video,
            "media_items": media_items,
            "count": len(media_items),
            "json_id": f"album-media-{album.pk}",
        })

    context = {
        "notices": notices,
        "notice_categories": notice_categories,
        "events": upcoming_events,
        "past_events": past_events,
        "albums": albums,
        "album_categories": sorted(album_categories_set, key=lambda x: x[1]),
    }
    return render(request, "news/news.html", context)
