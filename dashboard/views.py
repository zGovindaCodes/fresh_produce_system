
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from business.models import BusinessMembership


@login_required
def dashboard(request):
    membership = (
        BusinessMembership.objects
        .select_related("business")
        .filter(
            user=request.user,
            is_active=True,
            business__is_active=True,
        )
        .first()
    )

    if membership is None:
        raise PermissionDenied(
            "You do not have access to an active business."
        )

    context = {
        "business": membership.business,
        "membership": membership,
        "role": membership.role,
    }

    return render(request, "dashboard/index.html", context)
