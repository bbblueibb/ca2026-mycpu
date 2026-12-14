# Final independent validation

The original local make grade result was 95.4/100.
The six reference pipelines gave a lowest quiz score of 73.2/100.

The unmodified upstream grading script reported 47.4/100.
Tasks 1, 2, 4 and 5 failed; task 3 passed.
Its temporary tree also lacked STUDENT_ID.

A source audit found that the script copied files from the blank
tables in EXERCISES.md but omitted two bug-only exercise files:
- 1-single-cycle/src/main/scala/mycpu/singlecycle/DataBus.scala
- 5-soc/src/main/scala/mycpu/soc/Axi4LiteChecker.scala

A separate grade-local.sh included these two files and STUDENT_ID.
No CPU implementation, test, assertion or scoring rule was changed
for this diagnostic rerun. The original grade.sh was left unchanged.

Tasks 1, 2, 4 and 5 then all passed, scoring 48/48.
Task 3 and the quiz were not repeated in this rerun.
This is a local diagnostic result, not an unmodified upstream pass.

The original log, source audit, scripts, patch and diagnostic results
are preserved in this directory. Earlier predictions remain unchanged.
