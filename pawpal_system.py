"""
PawPal - Smart Pet Care Management System

Core domain classes from diagrams/uml_draft.mmd, implemented for the
scheduling demo (main.py) and tests (tests/test_pawpal.py).

Relationships:
  - Owner has a one-to-many relationship with Pet  (Owner.pets)
  - Pet has a one-to-many relationship with Task    (Pet.tasks)
  - Each Task is assigned to exactly one Pet         (Task.pet)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import List, Optional


# ---------------------------------------------------------------------------
# Task
#   - Each Task is assigned to exactly one Pet (many-to-one with Pet).
# ---------------------------------------------------------------------------
@dataclass
class Task:
    type: str
    duration_minutes: int
    priority: str = "medium"  # "low" | "medium" | "high"
    recurrence: str = "none"  # "none" | "daily" | "weekly"
    # Lookup key into the pet-care knowledge base (see care_knowledge.py).
    # Blank means "no care rule to retrieve" (e.g. a plain walk or play session).
    care_key: str = ""
    scheduled_time: Optional[time] = None
    scheduled_date: Optional[date] = None
    pet: Optional["Pet"] = None
    is_completed: bool = False

    # Higher number = more urgent. Used by the scheduler to order tasks.
    _PRIORITY_RANK = {"high": 3, "medium": 2, "low": 1}

    @property
    def priority_rank(self) -> int:
        """Numeric urgency for sorting; unknown priorities fall to lowest."""
        return self._PRIORITY_RANK.get(self.priority.lower(), 0)

    @property
    def end_time(self) -> Optional[time]:
        """When this task finishes = start time + duration.

        Returns None for unscheduled tasks (no start time to add to).
        """
        if self.scheduled_time is None:
            return None
        # time objects can't be added to directly, so combine with a throwaway
        # date, add the minutes, then take the time part back off.
        start = datetime.combine(date.min, self.scheduled_time)
        return (start + timedelta(minutes=self.duration_minutes)).time()

    def overlaps(self, other: "Task") -> bool:
        """True if this task's time range collides with another's.

        Two ranges [start, end) overlap when each starts before the other ends.
        Unscheduled tasks (no time) never count as conflicts.
        """
        if self.scheduled_time is None or other.scheduled_time is None:
            return False
        return self.scheduled_time < other.end_time and other.scheduled_time < self.end_time

    def mark_complete(self) -> None:
        """Complete this task, respecting its recurrence.

        A one-off task ("none") is simply marked done. A recurring task isn't
        "finished" — completing today's occurrence rolls it forward to its next
        date and keeps it active, so it reappears in future plans.
        """
        step = {"daily": timedelta(days=1), "weekly": timedelta(weeks=1)}.get(self.recurrence)
        if step is None:
            self.is_completed = True  # one-off task: done for good
        else:
            # Next occurrence = tomorrow / next week from today.
            self.scheduled_date = date.today() + step
            self.is_completed = False  # stays active for its next date


# ---------------------------------------------------------------------------
# Pet
#   - A Pet is owned by exactly one Owner (see Owner.pets, one-to-many).
#   - A Pet can have several Tasks assigned to it (one-to-many with Task).
# ---------------------------------------------------------------------------
@dataclass
class Pet:
    name: str
    breed: str
    age: int
    weight_lbs: float
    tasks: List[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> None:
        """Assign a task to this pet and link the task back to it."""
        task.pet = self
        self.tasks.append(task)


# ---------------------------------------------------------------------------
# Owner
#   - An Owner owns one-to-many Pets (Owner "1" --> "1..*" Pet).
# ---------------------------------------------------------------------------
@dataclass
class Owner:
    name: str
    email: str
    phone: str
    # Free-text scheduling preferences shown as a side note on the plan.
    # This is context for the owner, not a hard constraint — priority still
    # drives the ordering.
    preferences: str = ""
    pets: List[Pet] = field(default_factory=list)

    def add_pet(self, pet: Pet) -> None:
        """Add a pet to this owner's list of pets."""
        self.pets.append(pet)

    def remove_pet(self, pet: Pet) -> None:
        """Remove a pet from this owner's list of pets."""
        if pet in self.pets:
            self.pets.remove(pet)
