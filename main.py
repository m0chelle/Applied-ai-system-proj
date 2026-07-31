"""
Manual test / demo for the PawPal system.

Creates an owner with two pets, assigns several tasks at different times,
and prints a readable "Today's Schedule" to the terminal.
"""

from datetime import date, time
from typing import Optional

from care_knowledge import CareKnowledgeBase
from pawpal_system import Owner, Pet, Task


def build_schedule(owner: Owner) -> list[Task]:
    """Choose and order an owner's tasks for the day.

    Constraints applied:
      1. Completed tasks are dropped (nothing left to plan for them).
      2. Higher-priority tasks come first (high > medium > low).
      3. Within the same priority, earlier scheduled times come first;
         unscheduled tasks sink to the end of their priority group.
    """
    all_tasks = [task for pet in owner.pets for task in pet.tasks]
    pending = [task for task in all_tasks if not task.is_completed]

    # Sort key: most urgent first (negate rank), then earliest date, then time.
    pending.sort(
        key=lambda t: (-t.priority_rank, t.scheduled_date or date.max, t.scheduled_time or time.max)
    )
    return pending


def find_conflicts(schedule: list[Task]) -> dict[int, list[Task]]:
    """Map each task's position in the plan to the tasks whose times collide.

    Compares every pair once; tasks with no scheduled time can't conflict.
    Keyed by list index (dataclasses aren't hashable, so we can't key by Task).
    """
    conflicts: dict[int, list[Task]] = {i: [] for i in range(len(schedule))}
    for i, a in enumerate(schedule):
        for j in range(i + 1, len(schedule)):
            b = schedule[j]
            if a.overlaps(b):
                conflicts[i].append(b)
                conflicts[j].append(a)
    return conflicts


def explain(task: Task, knowledge_base: Optional[CareKnowledgeBase] = None) -> str:
    """Explain why a task sits where it does in the plan."""
    reasons = [f"{task.priority} priority"]
    if task.scheduled_time is not None:
        reasons.append(f"fixed {task.scheduled_time.strftime('%I:%M %p')} slot")
    else:
        reasons.append("no fixed time, so placed last in its group")
    if task.recurrence != "none":
        reasons.append(f"repeats {task.recurrence}")

    if knowledge_base is not None:
        rule = knowledge_base.retrieve(task)
        if rule is not None:
            reasons.append(f"care rule: {rule.display}")
            if rule.note:
                reasons.append(rule.note)

    return ", ".join(reasons)


def print_schedule(owner: Owner) -> None:
    """Build the day's plan and print it, with a reason for each task."""
    header = f"  TODAY'S SCHEDULE for {owner.name}"
    print("=" * 60)
    print(header)
    if owner.preferences:
        print(f"  note: {owner.preferences}")
    print("=" * 60)

    schedule = build_schedule(owner)
    conflicts = find_conflicts(schedule)

    if not schedule:
        print("  (no tasks to plan)")
    else:
        for i, task in enumerate(schedule):
            slot = task.scheduled_time.strftime("%I:%M %p") if task.scheduled_time else "  --  "
            when_date = f" on {task.scheduled_date.strftime('%b %d')}" if task.scheduled_date else ""
            pet_name = task.pet.name if task.pet else "?"
            repeat = "" if task.recurrence == "none" else f" [{task.recurrence}]"
            print(f"  {slot}{when_date}  |  {pet_name:<8} {task.type} ({task.duration_minutes} min){repeat}")
            print(f"          why: {explain(task)}")
            if conflicts[i]:
                clashes = ", ".join(t.type for t in conflicts[i])
                print(f"          !! time conflict with: {clashes}")

    print("=" * 60)


def main() -> None:
    owner = Owner(
        name="Michelle",
        email="creative.michelle983@gmail.com",
        phone="555-0100",
        preferences="Prefers morning tasks; keep afternoons light.",
    )

    # Two pets.
    rex = Pet(name="Rex", breed="Labrador", age=3, weight_lbs=70.5)
    mia = Pet(name="Mia", breed="Siamese", age=2, weight_lbs=9.2)
    owner.add_pet(rex)
    owner.add_pet(mia)

    # Tasks with different priorities, times, and recurrence so the scheduler
    # has real work. The two 8:00-ish walks overlap on purpose to show conflict
    # detection: Morning Walk runs 8:00-8:30, so an 8:15 task collides with it.
    rex.add_task(Task(type="Morning Walk", duration_minutes=30, priority="medium",
                      recurrence="daily", scheduled_time=time(8, 0)))
    mia.add_task(Task(type="Litter Change", duration_minutes=10, priority="medium",
                      scheduled_time=time(8, 15)))
    mia.add_task(Task(type="Feeding", duration_minutes=10, priority="high",
                      recurrence="daily", scheduled_time=time(12, 30)))
    rex.add_task(Task(type="Vet Visit", duration_minutes=45, priority="high", scheduled_time=time(15, 15)))
    mia.add_task(Task(type="Brush Coat", duration_minutes=15, priority="low", recurrence="weekly"))

    print_schedule(owner)


if __name__ == "__main__":
    main()
