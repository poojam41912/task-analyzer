from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from .models import Task
from .serializers import TaskSerializer
from .scoring import compute_score, detect_cycle

@api_view(['POST'])
def analyze_tasks(request):
    strategy = request.GET.get("strategy", "smart")

    serializer = TaskSerializer(data=request.data, many=True)
    if not serializer.is_valid():
        return Response({"error": serializer.errors}, status=400)

    tasks_with_deps = []
    for item in serializer.validated_data:
        deps = item.pop("dependencies", [])  # handle ManyToMany properly
        task = Task(
            title=item['title'],
            due_date=item['due_date'],
            estimated_hours=item['estimated_hours'],
            importance=item['importance']
        )
        tasks_with_deps.append((task, deps))

    # Clear previous tasks
    Task.objects.all().delete()

    saved_tasks = []
    for task, deps in tasks_with_deps:
        task.save()  # save task first to assign ManyToMany
        if deps:
            task.dependencies.set(deps)
        saved_tasks.append(task)

    # Detect cycles
    for t in saved_tasks:
        if detect_cycle(t):
            return Response({"error": "Circular dependency detected"}, status=400)

    # Score tasks
    results = []
    for t in saved_tasks:
        score, explanation = compute_score(t, strategy)
        results.append({
    "id": t.id,
    "title": t.title,
    "due_date": t.due_date,
    "estimated_hours": t.estimated_hours,
    "importance": t.importance,
    "score": score,
    "explanation": explanation
})


    # Sort
    results = sorted(results, key=lambda x: x["score"], reverse=True)

    return Response(results)


@api_view(['GET'])
def suggest_tasks(request):
    tasks = Task.objects.all()
    scored = []
    for t in tasks:
        score, explanation = compute_score(t, "smart")
        scored.append({
            "title": t.title,
            "score": score,
            "explanation": explanation
        })

    scored = sorted(scored, key=lambda x: x["score"], reverse=True)[:3]
    return Response(scored)
