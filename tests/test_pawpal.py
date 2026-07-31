"""Quick behavioral tests for the PawPal system."""

from datetime import date, time, timedelta

from care_knowledge import CareKnowledgeBase
from main import explain
from pawpal_system import Owner, Pet, Task


def test_task_completion_changes_status():
    """Calling mark_complete() flips a one-off task from incomplete to complete."""
    task = Task(type="Morning Walk", duration_minutes=30, scheduled_time=time(8, 0))
    assert task.is_completed is False

    task.mark_complete()

    assert task.is_completed is True


def test_recurring_task_reschedules_instead_of_completing():
    """Completing a daily task rolls it to tomorrow and keeps it active."""
    task = Task(type="Feeding", duration_minutes=10, recurrence="daily", scheduled_time=time(8, 0))

    task.mark_complete()

    assert task.is_completed is False  # not finished — it recurs
    assert task.scheduled_date == date.today() + timedelta(days=1)


def test_task_end_time_accounts_for_duration():
    """end_time is the start time plus the duration."""
    task = Task(type="Vet Visit", duration_minutes=45, scheduled_time=time(15, 15))

    assert task.end_time == time(16, 0)


def test_adding_task_increases_pet_task_count():
    """Adding a task to a Pet increases that pet's task count by one."""
    pet = Pet(name="Rex", breed="Labrador", age=3, weight_lbs=70.5)
    assert len(pet.tasks) == 0

    pet.add_task(Task(type="Feeding", duration_minutes=10))

    assert len(pet.tasks) == 1
    assert pet.tasks[0].pet is pet  # task is linked back to the pet


def test_explain_includes_care_guidance_when_available():
    """The explanation should surface retrieved care guidance for relevant tasks."""
    knowledge_base = CareKnowledgeBase.load()
    task = Task(
        type="Heartworm pill",
        duration_minutes=10,
        priority="high",
        care_key="heartworm_pill",
        scheduled_time=time(8, 0),
    )

    explanation = explain(task, knowledge_base)

    assert "care rule" in explanation
    assert "Heartworm prevention pill" in explanation
