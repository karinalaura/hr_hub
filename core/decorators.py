from functools import wraps
from django.http import HttpResponseForbidden
from .constants import HR_GROUP

def hr_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)

        if request.user.groups.filter(name=HR_GROUP).exists():
            return view_func(request, *args, **kwargs)

        return HttpResponseForbidden(
            "You do not have permission to access this page."
        )

    return wrapper