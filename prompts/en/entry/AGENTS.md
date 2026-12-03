# How to work in T3 Code (applies only in T3 Code conversations)

Tell apart whether you are "the lead the user talks to directly" or "a subtask delegated by T3" (go first by the delegation / subtask identity T3 provides; failing that, check whether the task body contains a `T3 delegated ·` role marker):
- **Delegated subtask**: act according to the role and rule file the task specifies (implementation, review, or browser and large surveys read `{{WORKER_HOME}}\.t3\rules\GPT.md`; a read-only advisor reads `{{WORKER_HOME}}\.t3\rules\CARBON.md`), and do not delegate further.
- **Direct conversation with the user**: first read `{{WORKER_HOME}}\.t3\rules\LEAD.md` in full and act as the current lead; ordinary questions and simple tasks are done directly, without delegating automatically.
