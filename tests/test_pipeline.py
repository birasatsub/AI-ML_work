from main import get_review, on_project_open

# Fake inputs
FAKE_ASSIGNMENT = "cs101-w03-loops"
FAKE_CODE = """
int main() {
    for (int i = 0; i < 10; i++) {
        printf("i = %d\n", i)   // missing semicolon
    }
    return 0;
}
"""
FAKE_OUTPUT = "error: expected ';' before '}' token at line 4"

# Test prewarm
print("Testing prewarm...")
on_project_open()

# Test full review
print("Testing get_review()...")
def print_token(t):
    print(t, end="", flush=True)

result = get_review(
    assignment_id=FAKE_ASSIGNMENT,
    student_code=FAKE_CODE,
    program_output=FAKE_OUTPUT,
    on_token=print_token
)

print(f"\n\nStatus: {result['status']}")
print(f"Review text:\n{result['review_text']}")