from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'tasks', views.TaskViewSet, basename='task')
router.register(r'tasklists', views.TaskListViewSet, basename='tasklist')

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('', include(router.urls)),
    path('tasks/', views.TaskViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='task_list'),

    # Дополнительные URL для задач
    path('tasks/<int:pk>/assign/', views.TaskViewSet.as_view({
        'post': 'assign'
    }), name='task_assign'),

    path('tasks/<int:pk>/complete/', views.TaskViewSet.as_view({
        'post': 'complete'
    }), name='task_complete'),

    # URL для списка списков задач
    path('tasklists/', views.TaskListViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='tasklist_list'),
]