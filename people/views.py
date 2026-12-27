from django.shortcuts import render

from .models import Leader, FacultyMember


def people_list(request):
    faculty = FacultyMember.objects.filter(is_active=True)
    specializations = sorted({f.specialization.strip() for f in faculty if f.specialization.strip()})
    designations = sorted({f.designation.strip() for f in faculty if f.designation.strip()})
    context = {
        "dean": Leader.objects.filter(role="dean").first(),
        "hod": Leader.objects.filter(role="hod").first(),
        "faculty": faculty,
        "specializations": specializations,
        "designations": designations,
        "faculty_count": faculty.count(),
    }
    return render(request, "people/people.html", context)
