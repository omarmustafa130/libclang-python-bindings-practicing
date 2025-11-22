"""
Tutorial 3: Finding Functions
Learn how to search the AST for specific elements
"""

from clang.cindex import Index, CursorKind
import os



def find_functions(cursor):
    """
    Find all functions in the AST
    
    Returns a list of dictionaries with function information
    """
    functions = []
    def visit(node):
        # Check if this node is a function
        if node.kind == CursorKind.FUNCTION_DECL:
            # Extract function information
            func_info = {
                'name': node.spelling,
                'return_type': node.result_type.spelling,
                'location': node.location.line,
                'parameters': []
            }

            # Find parameters
            for child in node.get_children():
                if child.kind == CursorKind.PARM_DECL:
                                        func_info['parameters'].append({
                        'name': child.spelling,
                        'type': child.type.spelling
                    })
            
            functions.append(func_info)
        
        for child in node.get_children():
            visit(child)

    visit(cursor)
    return functions

# Main program
print("=" * 70)
print("TUTORIAL 3: FINDING FUNCTIONS")
print("=" * 70)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
c_file_path = os.path.join(SCRIPT_DIR, "calculator.c")

# parse the file
index = Index.create()
translation_unit=index.parse(c_file_path)

# find all functions
functions = find_functions(translation_unit.cursor)

for i, func in enumerate(functions, 1):
    print(f"{i}. Function: {func['name']}")
    print(f"   Return Type: {func['return_type']}")
    print(f"   Location: Line {func['location']}")
    
    if func['parameters']:
        print(f"   Parameters:")
        for param in func['parameters']:
            print(f"     - {param['type']} {param['name']}")
    else:
        print(f"   Parameters: (none)")
    
    print()

print("=" * 70)
print(f"SUMMARY: Found {len(functions)} functions")
print("=" * 70)