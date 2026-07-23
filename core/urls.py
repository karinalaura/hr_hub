from django.urls import path
from .import views
from .views import dashboard

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("my-profile/",views.my_profile,name="my_profile",),
    path('employees/<int:pk>/',views.employee_detail,name='employee_detail'),
    path('employees/<int:pk>/edit/',views.edit_employee,name='edit_employee'),
    path('employees/search/',views.employee_search,name='employee_search'),
    path('employees/<int:pk>/tickets/new/',views.create_ticket_from_employee,name='create_ticket_from_employee'),
    path('tickets/<int:pk>/',views.ticket_detail,name='ticket_detail'),
    path('tickets/',views.ticket_list,name='ticket_list'),
    path('tickets/<int:pk>/add-update/',views.add_update,name='add_update')
]