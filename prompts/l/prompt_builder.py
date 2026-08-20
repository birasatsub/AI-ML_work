from prompts.system_prompt import SYSTEM_PROMPT_TEMPLATE

def assemble_prompt(retrieved_chunks: str, student_code: str, program_output: str) -> str:
    return SYSTEM_PROMPT_TEMPLATE.format(
        retrieved_chunks=retrieved_chunks,
        student_code=student_code,
        program_output=program_output
    )