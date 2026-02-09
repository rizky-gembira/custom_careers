import frappe

def get_context(context):
    context.no_cache = 1

    job_route = frappe.local.request.path.split("/")[-1]

    job = frappe.get_all(
        "Job Opening",
        filters={
            "route": ["like", f"%{job_route}"],
            "status": "Open"
        },
        fields=[
            "name",
            "job_title",
            "department",
            "description"
        ],
        limit=1
    )

    if not job:
        frappe.throw("Lowongan tidak ditemukan", frappe.DoesNotExistError)

    context.job = job[0]
