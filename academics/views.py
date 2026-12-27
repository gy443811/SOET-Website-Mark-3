from django.shortcuts import render, get_object_or_404
from django.db.models import Count

from .models import Course, Subject


def course_list(request):
    courses = (
        Course.objects.filter(is_active=True)
        .annotate(subject_count=Count("subjects"))
    )
    degree_types = sorted({c.degree_type for c in courses})
    return render(
        request,
        "academics/course_list.html",
        {"courses": courses, "degree_types": degree_types},
    )


def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug, is_active=True)
    subjects = course.subjects.annotate(material_count=Count("materials"))
    semesters = sorted({s.semester for s in subjects})
    return render(
        request,
        "academics/course_detail.html",
        {"course": course, "subjects": subjects, "semesters": semesters},
    )


def subject_detail(request, slug, subject_slug):
    course = get_object_or_404(Course, slug=slug, is_active=True)
    subject = get_object_or_404(Subject, course=course, slug=subject_slug)
    materials = subject.materials.all()
    grouped = {
        "notes": materials.filter(material_type="notes"),
        "syllabus": materials.filter(material_type="syllabus"),
        "pyq": materials.filter(material_type="pyq"),
    }
    return render(
        request,
        "academics/subject_detail.html",
        {
            "course": course,
            "subject": subject,
            "grouped": grouped,
            "total_materials": materials.count(),
        },
    )
