from .constants import HR_GROUP

def user_roles(request):
    if not request.user.is_authenticated:
        return {
            "is_hr": False,
            "is_employee": False,
        }

    return {
        "is_hr": (
            request.user.is_superuser
            or request.user.groups.filter(name=HR_GROUP).exists()
        ),
        "is_employee": request.user.groups.filter(name="Employees").exists(),
    }