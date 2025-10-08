from django.shortcuts import get_object_or_404, render
from django.views.generic import TemplateView
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.utils import timezone
from task.models import Task, TaskList
from task.serializers import TaskSerializer, TaskListSerializer
from users.models import CustomUser

class HomeView(TemplateView):
    template_name = 'task/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tasks'] = Task.objects.all()
        context['tasklists'] = TaskList.objects.all()
        return context


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all().order_by('-created_at')
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def get_queryset(self):
        queryset = super().get_queryset()

        assignee = self.request.query_params.get('assignee')
        status = self.request.query_params.get('status')
        due_date = self.request.query_params.get('due_date')

        if assignee:
            queryset = queryset.filter(assignee=assignee)
        if status:
            queryset = queryset.filter(status=status)
        if due_date:
            queryset = queryset.filter(due_date=due_date)

        return queryset

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        task = self.get_object()

        if request.user != task.assignee:
            return Response({'error': 'Нет прав'}, status=status.HTTP_403_FORBIDDEN)

        task.is_completed = True
        task.completed_at = timezone.now()
        task.save()

        return Response({'message': 'Задача выполнена'}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        task = self.get_object()

        if not request.user.has_perm('task.change_task'):
            return Response({'error': 'Нет прав'}, status=status.HTTP_403_FORBIDDEN)

        assignee_id = request.data.get('assignee')
        if not assignee_id:
            return Response({'error': 'Не указан исполнитель'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            assignee = CustomUser.objects.get(pk=assignee_id)
            task.assignee = assignee
            task.save()
            return Response({'message': 'Исполнитель назначен'}, status=status.HTTP_200_OK)
        except CustomUser.DoesNotExist:
            return Response({'error': 'Пользователь не найден'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def update_due_date(self, request, pk=None):
        task = self.get_object()

        if not request.user.has_perm('task.change_task'):
            return Response({'error': 'Нет прав'}, status=status.HTTP_403_FORBIDDEN)

        due_date = request.data.get('due_date')
        if not due_date:
            return Response({'error': 'Не указана дата'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            task.due_date = due_date
            task.save()
            return Response({'message': 'Срок обновлен'}, status=status.HTTP_200_OK)
        except:
            return Response({'error': 'Неверный формат даты'}, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()

        if request.user != instance.created_by and not request.user.has_perm('task.change_task'):
            return Response({'error': 'Нет прав на изменение задачи'}, status=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()

        if request.user != instance.created_by:
            return Response({'error': 'Нет прав на удаление задачи'}, status=status.HTTP_403_FORBIDDEN)

        instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TaskListViewSet(viewsets.ModelViewSet):
    queryset = TaskList.objects.all()
    serializer_class = TaskListSerializer
    permission_classes = permissions.IsAuthenticated

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def add_task(self, request, pk=None):
        task_list = self.get_object()
        task = Task(
            title=request.data.get('title'),
            description=request.data.get('description'),
            created_by=request.user,
            assignee=request.data.get('assignee')
        )
        task.save()
        task_list.task_set.add(task)
        return Response({'message': 'Задача добавлена в список'}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['delete'])
    def remove_task(self, request, pk=None):
        task_list = self.get_object()
        task = get_object_or_404(Task, pk=pk)
        task_list.task_set.remove(task)
        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
