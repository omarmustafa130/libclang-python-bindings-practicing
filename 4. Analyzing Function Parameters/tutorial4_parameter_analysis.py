"""
Tutorial 4: Analyzing Function Parameters
Learn to extract detailed type information
"""
import os
from clang.cindex import Index, CursorKind, TypeKind

def analyze_parameter_type(param_type):
    """
    Analyze a parameter's type in detail
    
    Returns a dictionary with type information
    """
    info = {
        'spelling': param_type.spelling,
        'kind': param_type.kind.name,
        'is_pointer': param_type.kind == TypeKind.POINTER,
        'is_const': param_type.is_const_qualified(),
        'is_array': param_type.kind == TypeKind.CONSTANTARRAY,
    }
    
    # If it's a pointer, get what it points to
    if info['is_pointer']:
        pointee = param_type.get_pointee()
        info['points_to'] = pointee.spelling
        info['points_to_const'] = pointee.is_const_qualified()
    
    return info

def analyze_functions(cursor):
    """Find and analyze all functions"""
    functions = []
    
    def visit(node):
        if node.kind == CursorKind.FUNCTION_DECL:
            func_info = {
                'name': node.spelling,
                'parameters': []
            }
            
            for child in node.get_children():
                if child.kind == CursorKind.PARM_DECL:
                    param_info = {
                        'name': child.spelling,
                        'type_info': analyze_parameter_type(child.type)
                    }
                    func_info['parameters'].append(param_info)
            
            if func_info['parameters']:  # Only include functions with parameters
                functions.append(func_info)
        
        for child in node.get_children():
            visit(child)
    
    visit(cursor)
    return functions

# Main program
print("=" * 70)
print("TUTORIAL 4: PARAMETER ANALYSIS")
print("=" * 70)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
c_file_path = os.path.join(SCRIPT_DIR, 'types_demo.c')
print(c_file_path)
index = Index.create()
translation_unit = index.parse(c_file_path)

functions = analyze_functions(translation_unit.cursor)

print(f"\nAnalyzing {len(functions)} functions:\n")

for func in functions:
    print(f"Function: {func['name']}")
    print("-" * 60)
    
    for param in func['parameters']:
        name = param['name']
        tinfo = param['type_info']
        
        print(f"  Parameter: {name}")
        print(f"    - Full Type: {tinfo['spelling']}")
        print(f"    - Type Kind: {tinfo['kind']}")
        print(f"    - Is Pointer: {tinfo['is_pointer']}")
        print(f"    - Is Const: {tinfo['is_const']}")
        
        if tinfo['is_pointer']:
            print(f"    - Points to: {tinfo['points_to']}")
            print(f"    - Points to const: {tinfo['points_to_const']}")
        
        print()
    
    print()

print("=" * 70)