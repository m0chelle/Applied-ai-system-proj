# Model Card: PawPal+

## Responsible AI Reflection
This project was built as a management system integrating AI tools for pet care planning. The goal was not to replace veterinary advice, but to support owners with structured scheduling and care reminders.

### How I Collaborated with AI
I used AI as a coding and planning assistant while building the project. It helped me quickly structure the app, propose a clear object model for owners/pets/tasks, and refine the README and architecture description. This was especially useful when I wanted to turn a rough idea into a more organized system.

### One Helpful AI Suggestion
A helpful suggestion was to structure the app around a clear domain model with separate classes for Owner, Pet, and Task. That made the scheduling logic easier to reason about and helped me build tests more naturally.

### One Flawed AI Suggestion
A less useful suggestion was to treat the system as if it were a fully conversational AI assistant. That would have made the project more complex than necessary for this assignment and would have weakened the transparency and reliability of the system. In this domain, a simpler, explainable workflow was a better fit.

### Biases and Safety Considerations
The system is rule-based and uses a small curated knowledge base, so it may reflect the assumptions present in that source data. It is not designed to make medical or behavioral diagnoses. Users should treat it as a planning aid, not as a replacement for veterinary guidance or personal judgment.

### Testing Results
The project includes automated unit tests for task completion, recurring tasks, duration handling, pet-task linking, and retrieval-based explanation behavior. Running `python -m pytest -q` produced 5 passing tests.

### System Limitations
- The app is not a veterinary diagnosis tool and should NOT be treated as medical advice.
- The knowledge base is limited to the rules included in the project and does not cover all pet-care situations.
- The scheduling logic is rule-based and deterministic, so it does not learn from new user behavior over time.
- The system is best understood as a planning assistant, not a substitute for professional judgment.
