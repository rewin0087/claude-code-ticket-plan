"""Is the plan complete enough for its stage? PlanChecker runs one check class per concern.

  draft / refine : every section present, todos well formed, no local paths or secrets
  approve        : also no open '>>' comments, no unanswered open questions, and a decided approach option
FAIL blocks; WARN is for Claude to judge.
"""
