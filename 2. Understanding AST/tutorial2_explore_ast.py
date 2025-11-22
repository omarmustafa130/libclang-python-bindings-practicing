"""
Tutorial 2: Understanding the AST
Learn how to traverse the AST and see its structure
"""

from clang.cindex import Index, CursorKind
import os 
def print_cursor(cursor, indent=0):
    """
    Print a cursor and its basic information
    
    Parameters:
    - cursor: The cursor to print
    - indent: How many spaces to indent (for tree visualization)
    """
    # Create indentation for tree structure
    spacing = "  " * indent
    
    # Print cursor information
    print(f"{spacing}+-- {cursor.kind.name}")
    print(f"{spacing}-   Name: {cursor.spelling}")
    print(f"{spacing}-   Type: {cursor.type.spelling}")

    # Show location if available
    if cursor.location.file:
        print(f"{spacing}-   Location: Line {cursor.location.line}")
    
    print()

def explore_ast(cursor, indent=0, max_depth=3):
    """
    Recursively explore the AST
    
    Parameters:
    - cursor: Current cursor position
    - indent: Current indentation level
    - max_depth: Maximum depth to explore (prevent overwhelming output)
    """
    # Stop if we've gone too deep
    if indent > max_depth:
        return
    
    # Print current cursor
    print_cursor(cursor, indent)
    
    # Recursively explore children
    for child in cursor.get_children():
        explore_ast(child, indent + 1, max_depth)

# Main program
print("=" * 70)
print("TUTORIAL 2: EXPLORING THE AST")
print("=" * 70)

# Locate the C file
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
c_file_path = os.path.join(SCRIPT_DIR, "simple.c")
print(c_file_path)
# Parse the file
index = Index.create()
translation_unit = index.parse(c_file_path)

print("\nAST Structure (showing 3 levels deep):\n")
explore_ast(translation_unit.cursor, max_depth=3)

print("=" * 70)
print("TIP: The tree structure shows how code is organized")
print("     Each '+--' is a node in the tree")
print("=" * 70)