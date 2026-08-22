import threading
import datetime

from llm.ollama_client import call_ollama, call_ollama_with_retry, prewarm
from filters.output_filter import output_filter
from fallback.fallback_template import build_fallback
from prompts.prompt_builder import assemble_prompt
from retrieval.retrieval import get_relevant_notes, lookup_assignment


def _log_to_orchestrator(assignment_id: str, status: str, filter_fired: bool):
    log_entry = {
        "assignment_id": assignment_id,
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "status": status,
        "filter_fired": filter_fired
    }
    print(f"[LOG] {log_entry}")


def on_project_open():
    threading.Thread(target=prewarm, daemon=True).start()


def get_review(
    assignment_id: str,
    student_code: str,
    program_output: str,
    on_token=None
) -> dict:
    unit_id, unit_title, week = lookup_assignment(assignment_id)
    chunks = get_relevant_notes(unit_id, program_output)
    prompt = assemble_prompt(
        retrieved_chunks="\n".join(chunks),
        student_code=student_code,
        program_output=program_output
    )

    filter_fired = False
    response = call_ollama(prompt, on_token=on_token)

    if output_filter(response):
        filter_fired = True
        response = call_ollama_with_retry(prompt, on_token=on_token)

        if output_filter(response):
            fallback_text = build_fallback(
                assignment_id=assignment_id,
                title=unit_title,
                unit_title=unit_title,
                week=week,
                misconception_1=chunks[0] if chunks else "Review this week's notes.",
                misconception_2=chunks[1] if len(chunks) > 1 else "",
                first_error_line=program_output.splitlines()[0] if program_output else ""
            )
            threading.Thread(
                target=_log_to_orchestrator,
                args=(assignment_id, "fallback", filter_fired),
                daemon=True
            ).start()
            return {"status": "fallback", "review_text": fallback_text}

        status = "retry_ok"
    else:
        status = "ok"

    threading.Thread(
        target=_log_to_orchestrator,
        args=(assignment_id, status, filter_fired),
        daemon=True
    ).start()

    return {"status": status, "review_text": response}