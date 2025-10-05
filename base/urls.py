from django.urls import path
from django.contrib.auth import views as auth_views
from .views import (
    TaskList,
    TaskCreateView,
    TaskUpdateView,
    TaskDeleteView,
    TaskCalendarView,
    tasks_by_day,
    toggle_task_complete,
    register_view
)

urlpatterns = [
    path('', TaskCalendarView.as_view(), name='task-calendar'),
    path('tasks/', TaskList.as_view(), name='tasks'),
    path('add/', TaskCreateView.as_view(), name='task-create'),
    path('edit/<int:pk>/', TaskUpdateView.as_view(), name='task-edit'),
    path('delete/<int:pk>/', TaskDeleteView.as_view(), name='task-delete'),
    path('tasks/<int:year>/<int:month>/<int:day>/', tasks_by_day, name='tasks-by-day'),
    path('toggle/<int:pk>/', toggle_task_complete, name='task-toggle-complete'),
    path('register/', register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
]
