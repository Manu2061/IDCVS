
import json

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group, User
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.citizens.models import AuditLog, CitizenshipApplication
from datetime import date

from django.db.models.functions import TruncMonth
from django.utils import timezone


def is_system_admin(user):
    return user.is_authenticated and (
        user.is_superuser
        or user.groups.filter(name="System Admins").exists()
    )


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()

            if is_system_admin(user):
                login(request, user)
                return redirect("admin_dashboard:dashboard")

            messages.error(
                request,
                "This account is not allowed to access the admin dashboard."
            )
    else:
        form = AuthenticationForm()

    return render(
        request,
        "admin_dashboard/login.html",
        {"form": form}
    )


def logout_view(request):
    logout(request)
    return redirect("admin_dashboard:login")


@login_required(login_url="admin_dashboard:login")
@user_passes_test(is_system_admin, login_url="admin_dashboard:login")
def dashboard(request):
    ward_group, _ = Group.objects.get_or_create(name="Ward Officers")
    dao_group, _ = Group.objects.get_or_create(name="DAO Officers")

    citizen_users = (
        User.objects
        .exclude(groups__in=[ward_group, dao_group])
        .exclude(is_superuser=True)
        .distinct()
    )

    applications = (
        CitizenshipApplication.objects
        .select_related("citizen")
        .order_by("-created_at")
    )

    ward_users = User.objects.filter(groups=ward_group)
    dao_users = User.objects.filter(groups=dao_group)

    # --------------------------------------------------
    # APPLICATION STATISTICS
    # --------------------------------------------------

    total_applications = applications.count()

    pending_ward = applications.filter(
        status=CitizenshipApplication.Status.SUBMITTED
    ).count()

    rejected_applications = applications.filter(
        status__in=[
            CitizenshipApplication.Status.WARD_REJECTED,
            CitizenshipApplication.Status.DAO_REJECTED,
        ]
    ).count()

    issued_applications = applications.filter(
        status=CitizenshipApplication.Status.CITIZENSHIP_ISSUED
    ).count()

    # Application status distribution
    status_counts = {
        status_value: applications.filter(
            status=status_value
        ).count()
        for status_value, status_label
        in CitizenshipApplication.Status.choices
    }

    status_labels = [
        status_label
        for status_value, status_label
        in CitizenshipApplication.Status.choices
    ]

    status_values = [
        status_counts[status_value]
        for status_value, status_label
        in CitizenshipApplication.Status.choices
    ]

    # --------------------------------------------------
    # WARD-WISE APPLICATION WORKLOAD
    # --------------------------------------------------

    ward_workload = (
        applications
        .values("ward_number")
        .annotate(total=Count("id"))
        .order_by("ward_number")
    )

    ward_labels = [
        f"Ward {item['ward_number']}"
        for item in ward_workload
    ]

    ward_values = [
        item["total"]
        for item in ward_workload
    ]

    # --------------------------------------------------
    # WARD AND DAO APPROVAL / REJECTION STATISTICS
    # --------------------------------------------------

    audit_statistics = AuditLog.objects.aggregate(
        ward_approved=Count(
            "id",
            filter=Q(
                actor_role="Ward Officer",
                action="approved"
            )
        ),
        ward_rejected=Count(
            "id",
            filter=Q(
                actor_role="Ward Officer",
                action="rejected"
            )
        ),
        dao_approved=Count(
            "id",
            filter=Q(
                actor_role="DAO Officer",
                action="approved"
            )
        ),
        dao_rejected=Count(
            "id",
            filter=Q(
                actor_role="DAO Officer",
                action="rejected"
            )
        ),
    )





    # --------------------------------------------------
    # SIX-MONTH APPLICATION TRENDS
    # --------------------------------------------------

    today = timezone.localdate()

    months = []

    for offset in range(5, -1, -1):
        month_index = today.year * 12 + today.month - 1 - offset
        year, month = divmod(month_index, 12)
        months.append(date(year, month + 1, 1))

    month_keys = [month.strftime("%Y-%m") for month in months]

    month_labels = [month.strftime("%b %Y") for month in months]

    submitted_data = (
        CitizenshipApplication.objects
        .filter(created_at__date__gte=months[0])
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(total=Count("id"))
    )

    submitted_counts = {
        item["month"].strftime("%Y-%m"): item["total"]
        for item in submitted_data
    }

    issued_data = (
        CitizenshipApplication.objects
        .filter(issued_at__date__gte=months[0])
        .annotate(month=TruncMonth("issued_at"))
        .values("month")
        .annotate(total=Count("id"))
    )

    issued_counts = {
        item["month"].strftime("%Y-%m"): item["total"]
        for item in issued_data
    }

    monthly_submitted = [
        submitted_counts.get(key, 0) for key in month_keys
    ]

    monthly_issued = [
        issued_counts.get(key, 0) for key in month_keys
    ]




    # --------------------------------------------------
    # RECENT AUDIT ACTIVITIES
    # --------------------------------------------------

    recent_activities = (
        AuditLog.objects
        .select_related("application", "actor")
        .order_by("-created_at")[:5]
    )

    # --------------------------------------------------
    # DASHBOARD CONTEXT
    # --------------------------------------------------

    context = {
        "theme": "blue",
        "role": "System Admin",
        "user_label": request.user.username,

        "nav_items": [
            {
                "icon": "H",
                "label": "Dashboard",
                "url": "admin_dashboard:dashboard"
            },
            {
                "icon": "A",
                "label": "Audit History",
                "url": "admin_dashboard:audit_history"
            },
            {
                "icon": "D",
                "label": "Django Admin",
                "url": "admin:index"
            },
            {
                "icon": "L",
                "label": "Logout",
                "url": "admin_dashboard:logout"
            },
        ],

        "citizen_users": citizen_users,
        "ward_users": ward_users,
        "dao_users": dao_users,
        "applications": applications,

        "citizen_count": citizen_users.count(),
        "ward_count": ward_users.count(),
        "dao_count": dao_users.count(),
        "application_count": total_applications,
        "audit_count": AuditLog.objects.count(),

        # Analytics summary
        "pending_ward": pending_ward,
        "rejected_applications": rejected_applications,
        "issued_applications": issued_applications,

        # Chart data
        "status_chart_labels": json.dumps(status_labels),
        "status_chart_values": json.dumps(status_values),

        "ward_chart_labels": json.dumps(ward_labels),
        "ward_chart_values": json.dumps(ward_values),
        "monthly_chart_labels": json.dumps(month_labels),
        "monthly_submitted_values": json.dumps(monthly_submitted),
        "monthly_issued_values": json.dumps(monthly_issued),

        # Officer activity statistics
        "audit_statistics": audit_statistics,

        # Recent activities
        "recent_activities": recent_activities,
    }

    return render(
        request,
        "admin_dashboard/dashboard.html",
        context
    )


@login_required(login_url="admin_dashboard:login")
@user_passes_test(is_system_admin, login_url="admin_dashboard:login")
def audit_history(request):
    search_query = request.GET.get("q", "").strip()

    logs = (
        AuditLog.objects
        .select_related("application", "actor")
        .order_by("-created_at")
    )

    if search_query:
        filters = (
            Q(application__full_name__icontains=search_query)
            | Q(actor__username__icontains=search_query)
            | Q(action__icontains=search_query)
            | Q(actor_role__icontains=search_query)
        )

        numeric_id = search_query.upper().replace("APP-", "").strip()

        if numeric_id.isdigit():
            filters |= Q(application__id=int(numeric_id))

        logs = logs.filter(filters)

    total_audit_count = logs.count()

    paginator = Paginator(logs, 25)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "theme": "blue",
        "role": "System Admin",
        "user_label": request.user.username,

        "nav_items": [
            {
                "icon": "H",
                "label": "Dashboard",
                "url": "admin_dashboard:dashboard"
            },
            {
                "icon": "A",
                "label": "Audit History",
                "url": "admin_dashboard:audit_history"
            },
            {
                "icon": "L",
                "label": "Logout",
                "url": "admin_dashboard:logout"
            },
        ],

        "page_obj": page_obj,
        "search_query": search_query,
        "total_audit_count": total_audit_count,
    }

    return render(
        request,
        "admin_dashboard/audit_history.html",
        context
    )


@login_required(login_url="admin_dashboard:login")
@user_passes_test(is_system_admin, login_url="admin_dashboard:login")
def application_audit_history(request, pk):
    application = get_object_or_404(
        CitizenshipApplication,
        pk=pk
    )

    logs = (
        AuditLog.objects
        .filter(application=application)
        .select_related("actor", "application")
        .order_by("-created_at")
    )

    context = {
        "theme": "blue",
        "role": "System Admin",
        "user_label": request.user.username,

        "nav_items": [
            {
                "icon": "H",
                "label": "Dashboard",
                "url": "admin_dashboard:dashboard"
            },
            {
                "icon": "A",
                "label": "Audit History",
                "url": "admin_dashboard:audit_history"
            },
            {
                "icon": "L",
                "label": "Logout",
                "url": "admin_dashboard:logout"
            },
        ],

        "application": application,
        "audit_logs": logs,
    }

    return render(
        request,
        "admin_dashboard/application_audit_history.html",
        context
    )
