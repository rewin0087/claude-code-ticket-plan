"""The implementation report: the code's diff since the plan's base commit, plus what Claude found,
rendered as one self-contained HTML page.

  catalog/   data only: diff settings and format, languages, the template, the report's vocabulary
  diff/      collecting, parsing and annotating the diff (change blocks)
  data/      the report data Claude writes: loading, validating, coverage
  output/    where reports go, the HTML, the chat summary, opening the browser
  implementation_report.py   puts them together and records the report in the plan
"""
