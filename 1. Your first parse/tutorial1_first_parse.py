from clang.cindex import Index, TranslationUnit
import os

# Get directory where THIS script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Build absolute path to hello.c
c_file_path = os.path.join(SCRIPT_DIR, "hello.c")


# Step 1: Create an Index
# Think of this as opening a "code analysis session"
index = Index.create()

# Step 2: Parse the C file
# This reads the file and builds the AST
translation_unit = index.parse(
    c_file_path
)

# Step 3: Get the root cursor
# This is the starting point of the AST
cursor = translation_unit.cursor

# Step 4: Print basic information
print("=" * 70)
print("TUTORIAL 1: YOUR FIRST PARSE")
print("=" * 70)
print(f"\nFile parsed: hello.c")
print(f"Root cursor kind: {cursor.kind}") #You are looking at the top-level container of the file.
print(f"Root cursor spelling: {cursor.spelling}") #This is the name written in the source code for that element.
print(f"\nNumber of diagnostics (errors/warnings): {len(translation_unit.diagnostics)}")

# Step 5: Print any errors or warnings
if translation_unit.diagnostics:
    print("\nDiagnostics:")
    for diag in translation_unit.diagnostics:
        print(f"  Line {diag.location.line}: {diag.spelling}")
else:
    print("\n✓ No errors or warnings!")

print("\n" + "=" * 70)
print("SUCCESS! You've parsed your first C file!")
print("=" * 70)