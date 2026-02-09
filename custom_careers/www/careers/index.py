
import frappe
from frappe.utils import getdate, nowdate, formatdate


def get_context(context):
    context.no_cache = 1

    # =========================
    # Query Params
    # =========================
    search = frappe.form_dict.get("q")
    department = frappe.form_dict.get("department")
    area = frappe.form_dict.get("area")
    sort = frappe.form_dict.get("sort")

    today = getdate(nowdate())

    # =========================
    # Filters
    # =========================
    filters = {
        "status": "Open",
        "end_date": (">=", today)
    }

    if department:
        filters["department"] = department

    if area:
        filters["area"] = area

    if search:
        filters["job_title"] = ["like", f"%{search}%"]

    # =========================
    # Job List (RAW)
    # =========================
    jobs = frappe.get_all(
        "Job Opening",
        filters=filters,
        fields=[
            "name",
            "job_title",
            "department",
            "area",
            "route",
            "lower_range",
            "upper_range",
            "end_date"
        ]
    )

    # =========================
    # Post Processing
    # =========================
    for job in jobs:
        # ----- Salary Display -----
        if job.lower_range and job.upper_range:
            job.salary = (
                f"Rp {int(job.lower_range):,} - {int(job.upper_range):,}"
                .replace(",", ".")
            )
        elif job.lower_range:
            job.salary = (
                f"Rp {int(job.lower_range):,}+"
                .replace(",", ".")
            )
        else:
            job.salary = "-"

        # ----- Salary Sort Value (PENTING) -----
        job.salary_sort_value = (
            job.upper_range
            or job.lower_range
            or 0
        )

        # ----- Deadline -----
        job.end_date_formatted = (
            formatdate(job.end_date) if job.end_date else "-"
        )

        # ----- Remaining Days + Badge -----
        if job.end_date:
            remaining_days = (getdate(job.end_date) - today).days
            job.remaining_days = remaining_days

            if remaining_days == 0:
                job.remaining_text = "Berakhir hari ini"
                job.badge_class = "bg-danger"
            elif remaining_days <= 3:
                job.remaining_text = f"Sisa {remaining_days} hari"
                job.badge_class = "bg-warning text-dark"
            else:
                job.remaining_text = f"Sisa {remaining_days} hari"
                job.badge_class = "bg-success"
        else:
            job.remaining_text = "-"
            job.badge_class = "bg-secondary"

        # ----- Applicant Count -----
        job.applicant_count = frappe.db.count(
            "Job Applicant",
            {"job_title": job.name}
        )

        # ----- Closed Flag -----
        job.is_closed = bool(job.end_date and getdate(job.end_date) < today)

    # =========================
    # SORTING (INI KUNCI 🔑)
    # =========================
    if sort == "salary_desc":
        jobs = sorted(
            jobs,
            key=lambda x: x.salary_sort_value,
            reverse=True
        )

    elif sort == "salary_asc":
        jobs = sorted(
            jobs,
            key=lambda x: x.salary_sort_value
        )

    else:
        # default: closing soon
        jobs = sorted(
            jobs,
            key=lambda x: (x.end_date or getdate("2099-12-31"))
        )

    # =========================
    # Context
    # =========================
    context.jobs = jobs
    context.selected_sort = sort

    # =========================
    # Dropdowns
    # =========================
    context.departments = frappe.get_all(
        "Job Opening",
        filters={"status": "Open"},
        fields=["distinct department"],
        pluck="department"
    )

    context.areas = [
        "GORONTALO",
        "TILAMUTA",
        "MARISA",
        "MANADO",
        "BITUNG",
        "MAKASSAR",
        "SURABAYA"
    ]

    # =========================
    # Keep Filter State
    # =========================
    context.search = search
    context.selected_department = department
    context.selected_area = area



