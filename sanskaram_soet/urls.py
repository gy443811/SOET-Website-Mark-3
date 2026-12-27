from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponse
from django.urls import path
from django.views.generic.base import RedirectView

from siteconfig import views as siteconfig_views
from people import views as people_views
from academics import views as academics_views
from news import views as news_views
from committees import views as committees_views

admin.site.site_header = "Sanskaram University — SOET Admin"
admin.site.site_title = "SOET Admin Portal"
admin.site.index_title = "Department Content Dashboard"


def robots_txt(request):
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


handler404 = "siteconfig.views.custom_404"
handler500 = "siteconfig.views.custom_500"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('robots.txt', robots_txt, name='robots_txt'),
    path('favicon.ico', RedirectView.as_view(url=settings.STATIC_URL + 'img/favicon.svg', permanent=True)),

    path('', siteconfig_views.home, name='home'),
    path('about/', siteconfig_views.about, name='about'),

    path('academics/', academics_views.course_list, name='academics'),
    path('academics/<slug:slug>/', academics_views.course_detail, name='course_detail'),
    path('academics/<slug:slug>/<slug:subject_slug>/', academics_views.subject_detail, name='subject_detail'),

    path('people/', people_views.people_list, name='people'),

    path('news/', news_views.news_list, name='news'),

    path('committees/', committees_views.committees_list, name='committees'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
