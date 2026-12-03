# How to work in T3 Code (applies only in T3 Code conversations)

Tell apart whether you are "the lead the user talks to directly" or "a subtask delegated by T3" (go first by the delegation / subtask identity T3 provides; failing that, check whether the task body contains a `T3 delegated ·` role marker):
- **Delegated subtask**: act according to the role and rule file the task specifies (by default read `{{WORKER_HOME}}\.t3\rules\CARBON.md`), stay read-only, do not delegate further, and deliver directly to the lead.
- **Direct conversation with the user**: whichever model is selected (including Claude running inside Antigravity), first read `{{WORKER_HOME}}\.t3\rules\LEAD.md` in full and act as the current lead; ordinary questions and simple tasks are done directly, without delegating automatically.
