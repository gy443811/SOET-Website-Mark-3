import datetime
import shutil
import tempfile
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from academics.models import Course, Material, Subject
from committees.models import Committee, CommitteeMember
from news.models import Event, GalleryAlbum, GalleryItem, Notice
from people.models import FacultyMember, Leader
from siteconfig.models import Highlight, SiteSettings


def _make_test_image(size=(2000, 1200), color=(10, 40, 90), fmt="JPEG"):
    buf = BytesIO()
    Image.new("RGB", size, color).save(buf, format=fmt)
    ext = "jpg" if fmt == "JPEG" else fmt.lower()
    return SimpleUploadedFile(f"test.{ext}", buf.getvalue(), content_type=f"image/{ext}")


TEMP_MEDIA = tempfile.mkdtemp(prefix="soet_test_media_")


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class SOETSiteTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.client = Client()
        self.site = SiteSettings.load()
        self.today = timezone.now().date()
        self.course = Course.objects.create(
            name="B.Tech CSE",
            full_name="Bachelor of Technology in Computer Science & Engineering",
            code="301",
            duration_semesters=8,
        )
        self.subject = Subject.objects.create(
            course=self.course, code="301-101", name="Data Structures", semester=3, credits=4
        )
        self.material = Material.objects.create(
            subject=self.subject,
            material_type="notes",
            title="Unit 1 Notes",
            file=SimpleUploadedFile("unit1.pdf", b"%PDF-1.4\n%%EOF", content_type="application/pdf"),
        )
        self.dean = Leader.objects.create(
            role="dean",
            name="Prof. Ganesh Kumar Dixit",
            designation="Dean, SOET",
            message="Welcome to SOET.",
            experience_years="21+ Years",
        )
        self.faculty = FacultyMember.objects.create(
            name="Dr. Prince",
            designation="Assistant Professor",
            specialization="Machine Learning",
        )
        self.notice = Notice.objects.create(
            title="Mid-Sem Exam Notice",
            category="exam",
            issued_by="Examination Cell",
            date=self.today,
            is_active=True,
        )
        self.upcoming_event = Event.objects.create(
            title="Future Tech Fest",
            date=self.today + datetime.timedelta(days=15),
            location="Auditorium",
            is_published=True,
        )
        self.past_event = Event.objects.create(
            title="Old Past Workshop",
            date=self.today - datetime.timedelta(days=30),
            location="Lab 1",
            is_published=True,
        )
        self.committee = Committee.objects.create(
            name="Academic Committee",
            purpose="Academic planning and review.",
        )
        CommitteeMember.objects.create(
            committee=self.committee, name="Prof. Yashpal Yadav", role="coordinator", designation="Professor"
        )
        self.album = GalleryAlbum.objects.create(
            title="Robotics Lab",
            category="lab",
            description="Hands-on lab.",
        )
        GalleryItem.objects.create(
            album=self.album,
            caption='Lab <script>alert("xss")</script>',
            image=_make_test_image(size=(800, 500)),
        )
        Highlight.objects.create(title="Modern Labs", description="Equipped labs", link_url="/about/#labs")

    def test_all_public_pages_return_200(self):
        urls = [
            reverse("home"),
            reverse("about"),
            reverse("academics"),
            reverse("course_detail", args=[self.course.slug]),
            reverse("subject_detail", args=[self.course.slug, self.subject.slug]),
            reverse("people"),
            reverse("news"),
            reverse("committees"),
            reverse("robots_txt"),
        ]
        for url in urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Expected 200 for {url}, got {resp.status_code}")

    def test_home_filters_out_past_events(self):
        resp = self.client.get(reverse("home"))
        self.assertContains(resp, "Future Tech Fest")
        self.assertNotContains(resp, "Old Past Workshop")

    def test_news_separates_upcoming_and_past_events(self):
        resp = self.client.get(reverse("news"))
        self.assertContains(resp, "Future Tech Fest")
        self.assertContains(resp, "Old Past Workshop")
        self.assertContains(resp, "Recent Past Events")

    def test_gallery_json_is_xss_safe(self):
        resp = self.client.get(reverse("news"))
        self.assertNotContains(resp, '<script>alert("xss")</script>')
        self.assertContains(resp, "\\u003Cscript\\u003E")

    def test_duplicate_slugs_are_deduplicated(self):
        s2 = Subject.objects.create(course=self.course, name="Data Structures", semester=4)
        self.assertNotEqual(self.subject.slug, s2.slug)
        c2 = Course.objects.create(name="B.Tech CSE", full_name="Duplicate Test")
        self.assertNotEqual(self.course.slug, c2.slug)
        cm2 = Committee.objects.create(name="Academic Committee")
        self.assertNotEqual(self.committee.slug, cm2.slug)

    def test_pillow_resizes_oversized_upload(self):
        hi = Highlight.objects.create(
            title="Oversized Test",
            description="Testing Pillow resize",
            image=_make_test_image(size=(2400, 1600)),
        )
        with Image.open(hi.image.path) as im:
            self.assertLessEqual(im.width, 1200)
            self.assertLessEqual(im.height, 800)

    def test_initials_strip_honorifics(self):
        self.assertEqual(self.dean.initials, "GD")
        self.assertEqual(self.faculty.initials, "PR")

    def test_404_uses_custom_template(self):
        resp = self.client.get("/does-not-exist-page/")
        self.assertEqual(resp.status_code, 404)
        self.assertContains(resp, "We couldn’t find that page", status_code=404)

    def test_admin_dashboard_and_changelists(self):
        User = get_user_model()
        admin_user = User.objects.create_superuser("testadmin", "admin@example.com", "StrongPass@123")
        self.client.force_login(admin_user)

        resp = self.client.get(reverse("admin:index"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Department Content Dashboard")
        self.assertContains(resp, "Quick Actions")
        self.assertContains(resp, "Content Readiness Checklist")

        # SiteSettings redirects straight to edit form
        resp_ss = self.client.get(reverse("admin:siteconfig_sitesettings_changelist"))
        self.assertEqual(resp_ss.status_code, 302)

        for admin_url in [
            reverse("admin:siteconfig_sitesettings_change", args=[self.site.pk]),
            reverse("admin:siteconfig_highlight_changelist"),
            reverse("admin:people_leader_changelist"),
            reverse("admin:people_facultymember_changelist"),
            reverse("admin:academics_course_changelist"),
            reverse("admin:academics_subject_changelist"),
            reverse("admin:academics_material_changelist"),
            reverse("admin:news_notice_changelist"),
            reverse("admin:news_event_changelist"),
            reverse("admin:news_galleryalbum_changelist"),
            reverse("admin:news_galleryitem_changelist"),
            reverse("admin:committees_committee_changelist"),
            reverse("admin:committees_committeemember_changelist"),
        ]:
            r = self.client.get(admin_url)
            self.assertEqual(r.status_code, 200, f"Admin page failed: {admin_url} -> {r.status_code}")

    def test_video_only_gallery_album_renders(self):
        va = GalleryAlbum.objects.create(title="Campus Tour Video", category="event")
        GalleryItem.objects.create(
            album=va,
            caption="Tour",
            video=SimpleUploadedFile("tour.mp4", b"fake-mp4-bytes", content_type="video/mp4"),
        )
        resp = self.client.get(reverse("news"))
        self.assertContains(resp, "Campus Tour Video")
        self.assertContains(resp, "<video")
