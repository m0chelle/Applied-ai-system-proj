from datetime import time

import streamlit as st

from care_knowledge import CareKnowledgeBase
from main import build_schedule, explain, find_conflicts
from pawpal_system import Owner, Pet, Task

st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")

st.title("🐾 PawPal+")

knowledge_base = CareKnowledgeBase.load()

st.markdown(
    """
Welcome to the PawPal+ starter app.

This app allows you to manage your pet care tasks and generate a daily schedule for you (ensures priority).
"""
)

with st.expander("About PawPal+", expanded=True):
    st.markdown(
        """
**PawPal+** is a pet care planning assistant. It helps a pet owner plan care tasks
for their pet(s) based on constraints like time, priority, and preferences.


"""
    )

with st.expander("How to use Pawpal+", expanded=True):
    st.markdown(
        """
1. Enter the owner's name at the top - create a single owner in the session so the pets & tasks stick around 
2. Add a pet (name, breed, age and weight) - shows up in current pets
3. Schedule tasks - pick a pet and add a task (title, duration, priority, how often it repeats)
4. Generate plan (click generate schedule) to see day
s Task ordered by priority, then date & time (each task shows a short "why") + tasks that overlap get a warning sign
5. Complete or reschedule button either to mark it done but a daily/weekly task rolls over to its next date
"""
    )

st.divider()

st.subheader("Owner")
owner_name = st.text_input("Owner name", value="Jordan")

# Persist a single Owner across reruns (the session "vault").
if "owner" not in st.session_state:
    st.session_state.owner = Owner(name=owner_name, email="", phone="")

owner = st.session_state.owner
owner.name = owner_name  # keep the persistent object in step with the input

st.divider()

# --- Add a Pet -------------------------------------------------------------
st.subheader("Add a Pet")
with st.form("add_pet_form", clear_on_submit=True):
    pet_name = st.text_input("Pet name", value="Mochi")
    breed = st.text_input("Breed", value="Mixed")
    col_a, col_b = st.columns(2)
    with col_a:
        age = st.number_input("Age (years)", min_value=0, max_value=40, value=2)
    with col_b:
        weight = st.number_input("Weight (lbs)", min_value=0.0, max_value=300.0, value=10.0)
    submitted_pet = st.form_submit_button("Add pet")

if submitted_pet:
    # Owner.add_pet handles the data; we just build the Pet from the form.
    owner.add_pet(Pet(name=pet_name, breed=breed, age=int(age), weight_lbs=float(weight)))
    st.success(f"Added {pet_name} to {owner.name}'s pets.")

if owner.pets:
    st.write("Current pets:")
    st.table(
        [
            {"name": p.name, "breed": p.breed, "age": p.age, "tasks": len(p.tasks)}
            for p in owner.pets
        ]
    )
else:
    st.info("No pets yet. Add one above.")

st.divider()

# --- Schedule a Task -------------------------------------------------------
st.subheader("Schedule a Task")
if not owner.pets:
    st.info("Add a pet first, then you can schedule tasks for it.")
else:
    with st.form("add_task_form", clear_on_submit=True):
        chosen_pet = st.selectbox("For which pet?", [p.name for p in owner.pets])
        task_title = st.text_input("Task title", value="Morning walk")
        col1, col2 = st.columns(2)
        with col1:
            duration = st.number_input("Duration (minutes)", min_value=1, max_value=240, value=20)
            priority = st.selectbox("Priority", ["low", "medium", "high"], index=2)
        with col2:
            recurrence = st.selectbox("Repeats", ["none", "daily", "weekly"])
            use_time = st.checkbox("Set a time", value=True)
            when = st.time_input("Scheduled time", value=time(8, 0))

        care_rule_options = [("No special care guidance", "")]
        care_rule_options.extend((display, key) for key, display in knowledge_base.available_rules())
        care_rule_labels = [label for label, _ in care_rule_options]
        selected_care_label = st.selectbox("Care guidance (optional)", care_rule_labels)
        care_key = next(value for label, value in care_rule_options if label == selected_care_label)

        submitted_task = st.form_submit_button("Add task")

    if submitted_task:
        # Find the chosen Pet, then let Pet.add_task handle the data.
        pet = next(p for p in owner.pets if p.name == chosen_pet)
        pet.add_task(
            Task(
                type=task_title,
                duration_minutes=int(duration),
                priority=priority,
                recurrence=recurrence,
                scheduled_time=when if use_time else None,
                care_key=care_key,
            )
        )
        st.success(f"Scheduled '{task_title}' for {pet.name}.")

st.divider()

# --- Generate the plan -----------------------------------------------------
st.subheader("Today's Plan")

# Remember that the plan was generated, so per-task buttons (which trigger
# reruns) don't collapse it. The plan itself is always rebuilt from `owner`.
if st.button("Generate schedule"):
    st.session_state.show_plan = True

if st.session_state.get("show_plan"):
    schedule = build_schedule(owner)
    conflicts = find_conflicts(schedule)
    if not schedule:
        st.warning("No tasks to plan yet. Add a pet and schedule a task first.")
    else:
        for i, task in enumerate(schedule):
            slot = task.scheduled_time.strftime("%I:%M %p") if task.scheduled_time else "—"
            when_date = f" on {task.scheduled_date.strftime('%b %d')}" if task.scheduled_date else ""
            pet_name = task.pet.name if task.pet else "?"
            repeat = "" if task.recurrence == "none" else f" · repeats {task.recurrence}"
            st.markdown(
                f"**{slot}**{when_date} · {pet_name} — {task.type} ({task.duration_minutes} min){repeat}"
            )
            st.caption(f"why: {explain(task, knowledge_base)}")
            if conflicts[i]:
                clashes = ", ".join(t.type for t in conflicts[i])
                st.warning(f"⚠ time conflict with: {clashes}")

            # One-off tasks finish; recurring tasks roll to their next date.
            label = "Mark complete" if task.recurrence == "none" else f"Done — reschedule ({task.recurrence})"
            if st.button(label, key=f"complete_{i}"):
                task.mark_complete()
                st.rerun()
