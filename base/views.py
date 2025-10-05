from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic.list import ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.views import View
from django.http import HttpResponseRedirect
from datetime import date, datetime
from collections import defaultdict
from .models import Task
from .forms import TaskForm

# -------------------
# Task List (All Tasks)
# -------------------
class TaskList(LoginRequiredMixin, ListView):
    model = Task
    context_object_name = 'tasks'
    template_name = 'base/task_list.html'
    login_url = 'login'

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)

# -------------------
# Task Create
# -------------------
class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'base/task_form.html'
    success_url = reverse_lazy('task-calendar')  # redirect to calendar after adding
    login_url = 'login'

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Task added successfully!")
        return super().form_valid(form)

# -------------------
# Task Update
# -------------------
class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'base/task_form.html'
    success_url = reverse_lazy('task-calendar')
    login_url = 'login'

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Task updated successfully!")
        return super().form_valid(form)

# -------------------
# Task Delete
# -------------------
class TaskDeleteView(LoginRequiredMixin, DeleteView):
    model = Task
    template_name = 'base/task_confirm_delete.html'
    success_url = reverse_lazy('task-calendar')
    login_url = 'login'

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Task deleted successfully!")
        return super().delete(request, *args, **kwargs)

# -------------------
# User Registration
# -------------------
def register_view(request):
    if request.user.is_authenticated:
        return redirect('task-calendar')

    form = UserCreationForm()
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('task-calendar')
    return render(request, 'register.html', {'form': form})

# -------------------
# Calendar View
# -------------------
class TaskCalendarView(LoginRequiredMixin, View):
    template_name = 'base/task_calendar.html'
    login_url = 'login'

    def get(self, request):
        today = date.today()
        year = int(request.GET.get('year', today.year))
        month = int(request.GET.get('month', today.month))

        import calendar
        cal = calendar.Calendar(firstweekday=6)
        month_days = cal.monthdatescalendar(year, month)

        user_tasks = Task.objects.filter(user=request.user, deadline__month=month, deadline__year=year)
        task_map = defaultdict(list)
        for task in user_tasks:
            task_map[task.deadline.date()].append(task)

        month_name = calendar.month_name[month]

        return render(request, self.template_name, {
            'month_days': month_days,
            'year': year,
            'month': month,
            'month_name': month_name,
            'task_map': task_map,
        })

# -------------------
# Tasks for a Single Day
# -------------------
def tasks_by_day(request, year, month, day):
    selected_date = datetime(year=int(year), month=int(month), day=int(day)).date()
    tasks = Task.objects.filter(user=request.user, deadline__date=selected_date)
    return render(request, 'base/tasks_by_day.html', {'tasks': tasks, 'date': selected_date})

# -------------------
# Toggle Task Complete
# -------------------
from django.views.decorators.http import require_POST

@require_POST
def toggle_task_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.complete = not task.complete
    task.save()
    return redirect(request.META.get('HTTP_REFERER', 'task-calendar'))
