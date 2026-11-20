from .models import BusinessMembership

def get_active_membership(request): # will return the active business membership forr current authenticated user

    if request.user.is_authenticated == False:
        return None

    memberships = BusinessMembership.objects.filter(
        user = request.user,
        is_active=True,
        business__is_active = True
    ).select_related("business")

    business_id = request.GET.get("business")

    if business_id:
        membership = memberships.filter(business_id=business_id).first()
        return membership

    business_id = request.session.get("active_business_id")

    if business_id:
        membership = memberships.filter(business_id=business_id).first()

        if membership:
            return membership

    return memberships.order_by("created_at","pk").first()

