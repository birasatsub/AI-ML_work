from config import DB_PATH

FALLBACK_TEMPLATE = """The reviewer could not produce a safe description of this
problem, so here is a structured pointer instead:

  Assignment : {assignment_id} — {title}
  Topic      : {unit_title} (Week {week})
  Review     : {misconception_1}
               {misconception_2}
  Start at   : {first_error_line} — read the message carefully

Talk to your teacher if you are still stuck after reviewing.
"""

def build_fallback(
    assignment_id, title, unit_title, week,
    misconception_1, misconception_2, first_error_line
):
    return FALLBACK_TEMPLATE.format(
        assignment_id=assignment_id,
        title=title,
        unit_title=unit_title,
        week=week,
        misconception_1=misconception_1,
        misconception_2=misconception_2,
        first_error_line=first_error_line
    )