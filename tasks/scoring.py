from datetime import date
from dateutil import parser

def days_until(due_date):
    if not due_date:
        return None
    try:
        due = parser.parse(str(due_date)).date()
    except:
        return None
    return (due - date.today()).days

def detect_cycle(task, visited=None, stack=None):
    if visited is None: visited = set()
    if stack is None: stack = set()

    if task.id in stack:
        return True  # cycle found

    stack.add(task.id)
    for dep in task.dependencies.all():
        if detect_cycle(dep, visited, stack):
            return True

    stack.remove(task.id)
    return False


def compute_score(task, strategy="smart"):
    urgency_score = 0
    importance_score = task.importance
    effort_score = max(1, 10 - task.estimated_hours)   # quick wins
    dependency_score = task.dependents.count()         # blocking tasks

    d = days_until(task.due_date)

    # Handle deadlines
    if d is not None:
        if d < 0:
            urgency_score = 15
        elif d == 0:
            urgency_score = 12
        elif d <= 3:
            urgency_score = 10
        elif d <= 7:
            urgency_score = 5
        else:
            urgency_score = 2

    # Strategy Weights
    weights = {
        "fast":     {"urg": 1,  "imp": 2, "eff": 5, "dep": 1},
        "impact":   {"urg": 1,  "imp": 5, "eff": 1, "dep": 1},
        "deadline": {"urg": 5,  "imp": 2, "eff": 1, "dep": 2},
        "smart":    {"urg": 4,  "imp": 4, "eff": 3, "dep": 3}
    }

    w = weights.get(strategy, weights["smart"])

    score = (
        urgency_score * w["urg"] +
        importance_score * w["imp"] +
        effort_score * w["eff"] +
        dependency_score * w["dep"]
    )

    explanation = {
        "urgency_score": urgency_score,
        "importance_score": importance_score,
        "effort_score": effort_score,
        "dependency_score": dependency_score,
        "strategy": strategy
    }

    return score, explanation
