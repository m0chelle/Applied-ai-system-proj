# PawPal+ — Intelligent Pet Care Planning Assistant

## Project Summary
This project builds on the original AI101 PawPal Starter App from Modules 1–3. That earlier version was a beginner-friendly pet-care assistant that helped users model pets and tasks, generate a simple daily plan, and explain basic scheduling choices. PawPal+ expands that foundation into a more complete planning system for pet owners by combining scheduling, conflict detection, and knowledge-based care guidance in one experience.

## Base Project
The base project is the AI101 PawPal Starter App, extended into a more structured planning assistant for pet-care routines.

## Why This Project Matters
Pet care is a high-frequency, high-context coordination problem. PawPal+ helps owners organize routines, reduce missed care tasks, and make safer decisions without pretending to replace a veterinarian. The goal is to make everyday pet management more structured, explainable, and less stressful.

## Architecture Overview
This app follows a simple, explainable AI-style architecture rather than a black-box chatbot design.

- The Streamlit interface collects owner, pet, and task information.
- The core domain model represents owners, pets, and care tasks.
- A scheduler orders tasks based on priority, timing, and recurrence.
- Conflict detection highlights overlapping tasks that could create problems.
- A retrieval-based knowledge layer pulls pet-care rules from the project knowledge base and uses them to support planning decisions.

The full Mermaid diagram is stored in [diagrams/pawpal_architecture.mmd](diagrams/pawpal_architecture.mmd).

## Setup Instructions
1. Open a terminal in the project folder.
2. Create and activate a Python virtual environment.
   - Windows PowerShell:
     - `py -m venv .venv`
     - `.\.venv\Scripts\Activate.ps1`
3. Install the dependencies:
   - `pip install -r requirements.txt`
4. Launch the app:
   - `streamlit run app.py`
5. Run the tests from the project root:
   - `python -m pytest -q`

## Example Inputs and Outputs
Here are three reproducible examples of the system’s behavior:

```text
Input: Add an owner named Jordan, a pet named Mochi, and a high-priority morning walk task.
Output: The scheduler places the walk into the plan and explains why it was prioritized.
```

```text
Input: Add a morning walk at 8:00 and a vet visit at 8:15.
Output: The app detects an overlap and warns the user about the conflict.
```

```text
Input: Add a task linked to a pet-care rule in the knowledge base.
Output: The app retrieves care guidance such as timing, food considerations, or spacing constraints and uses that context in the planning flow.
```

## Design Decisions
I built this project to emphasize clarity and usefulness over complexity.

- I used Streamlit because it allows a fast, interactive prototype for non-technical users.
- I kept the core logic in simple Python classes so the behavior is easy to understand and test.
- I chose a retrieval-based knowledge layer instead of a fully generative AI assistant because it is more transparent, predictable, and safer for this domain.
- Trade-off: the system is easier to trust and debug, but it is less conversational and less flexible than a fully LLM-driven assistant.

## Testing Summary
The project includes unit tests for task completion, recurring tasks, duration handling, pet-task linking, and retrieval-based explanation behavior.

- Verified result: `python -m pytest -q` completed successfully with 5 passing tests.
- What worked well: the object model and scheduling logic were straightforward to test.
- What was challenging: the initial test run needed a reliable import path; the current setup is now reproducible from the project root.
- What I learned: reproducibility matters, especially when working across different terminals and environments.

## Reproducible Execution Evidence
Command outputs and a demo run log are saved in [assets/reproducible_evidence.md](assets/reproducible_evidence.md) for reviewers.

## Reflection
This project taught me that AI is most valuable when it helps people reason about real-world problems in a structured, explainable way. I also learned that a strong system does not need to be overly complex to be useful; careful design, clear boundaries, and reliable testing often matter just as much as sophistication.

The responsible-AI reflection, including helpful and flawed AI suggestions, system limitations, and testing results, is documented in [model_card.md](model_card.md).
