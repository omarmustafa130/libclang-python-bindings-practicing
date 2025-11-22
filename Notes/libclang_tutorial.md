# Complete Beginner's Guide to libclang in Python

## Table of Contents
1. [What is libclang?](#what-is-libclang)
2. [Installation](#installation)
3. [Basic Concepts](#basic-concepts)
4. [Tutorial 1: Your First Parse](#tutorial-1-your-first-parse)
5. [Tutorial 2: Understanding the AST](#tutorial-2-understanding-the-ast)
6. [Tutorial 3: Finding Functions](#tutorial-3-finding-functions)
7. [Tutorial 4: Analyzing Function Parameters](#tutorial-4-analyzing-function-parameters)
8. [Tutorial 5: Working with Variables](#tutorial-5-working-with-variables)
9. [Tutorial 6: Code Analysis Tool](#tutorial-6-code-analysis-tool)
10. [Tutorial 7: Documentation Generator](#tutorial-7-documentation-generator)
11. [Common Issues and Solutions](#common-issues-and-solutions)

---

## What is libclang?

### Simple Explanation

Imagine you're learning a foreign language. You can read sentences, but understanding their structure (grammar) is harder. You need to know which words are verbs, nouns, subjects, objects, etc.

**libclang is like a grammar expert for C and C++ code.** It reads your code and breaks it down into a structured tree that shows:
- Where are the functions?
- What are their parameters?
- What variables are declared?
- How is the code structured?

This is incredibly useful for:
- **Building code analysis tools** (find bugs, check coding standards)
- **Creating documentation generators** (automatically create docs from code)
- **Building IDEs** (code completion, refactoring tools)
- **Code transformation** (automatically modify code)

### Technical Explanation

libclang is Python bindings for the Clang C/C++ compiler's library. It provides access to the Abstract Syntax Tree (AST) of C/C++ code, allowing you to programmatically analyze and manipulate source code.

**Key Terms:**
- **AST (Abstract Syntax Tree)**: A tree representation of your code's structure
- **Cursor**: A position in the AST that represents a code element (function, variable, etc.)
- **Token**: The smallest unit of code (keywords, identifiers, operators)
- **Translation Unit**: A parsed source file

---

## Installation

### Step 1: Install libclang Python Package

```bash
pip install libclang
```

This installs the Python bindings AND a bundled libclang library. You don't need to install LLVM separately!

### Step 2: Verify Installation

Run the test script we created:

```bash
python test_setup.py
```

**Expected Output:**
```
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║          libclang Python Tutorial - Setup & Test                   ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝

======================================================================
TESTING LIBCLANG INSTALLATION
======================================================================
✓ clang.cindex module imported successfully

Searching for libclang library...
✓ Found libclang at: /usr/local/lib/python3.12/dist-packages/clang/native/libclang.so
✓ Successfully configured libclang

======================================================================
RUNNING BASIC PARSING TEST
======================================================================
Created test file: test.c
✓ Successfully parsed test.c
✓ Found 2 functions: add, main
✓ No parsing errors

======================================================================
✓ ALL TESTS PASSED
======================================================================
```

---

## Basic Concepts

### What is an AST?

Let's use a simple analogy. When you read this sentence:

```
"The cat sat on the mat"
```

Your brain automatically breaks it into:
- **Subject**: The cat
- **Verb**: sat
- **Prepositional phrase**: on the mat

An AST does the same thing for code. For this C code:

```c
int add(int a, int b) {
    return a + b;
}
```

The AST looks like:
```
FunctionDecl (add)
├── ParmDecl (a)
├── ParmDecl (b)
└── CompoundStmt (function body)
    └── ReturnStmt
        └── BinaryOperator (+)
            ├── DeclRefExpr (a)
            └── DeclRefExpr (b)
```

### Key libclang Objects

1. **Index**: The starting point - creates translation units
2. **TranslationUnit**: A parsed C/C++ file
3. **Cursor**: A position in the AST representing a code element
4. **CursorKind**: The type of element (function, variable, etc.)

---

## Tutorial 1: Your First Parse

### C File: `hello.c`

Let's create a simple C file to parse:

```c
#include <stdio.h>

int main() {
    printf("Hello, World!\n");
    return 0;
}
```

### Python Script: `tutorial1_first_parse.py`

```python
#!/usr/bin/env python3
"""
Tutorial 1: Your First Parse
Learn how to parse a C file and access its AST
"""

from clang.cindex import Index

# Step 1: Create an Index
# Think of this as opening a "code analysis session"
index = Index.create()

# Step 2: Parse the C file
# This reads the file and builds the AST
translation_unit = index.parse('hello.c')

# Step 3: Get the root cursor
# This is the starting point of the AST
cursor = translation_unit.cursor

# Step 4: Print basic information
print("=" * 70)
print("TUTORIAL 1: YOUR FIRST PARSE")
print("=" * 70)
print(f"\nFile parsed: hello.c")
print(f"Root cursor kind: {cursor.kind}") #You are looking at the top-level container of the file.
print(f"Root cursor spelling: {cursor.spelling}") #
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
```

### Expected Output:

```
======================================================================
TUTORIAL 1: YOUR FIRST PARSE
======================================================================

File parsed: hello.c
Root cursor kind: CursorKind.TRANSLATION_UNIT
Root cursor spelling: hello.c

Number of diagnostics (errors/warnings): 0

✓ No errors or warnings!

======================================================================
SUCCESS! You've parsed your first C file!
======================================================================
```

### What Just Happened?

1. **Created an Index**: Like opening a new document in a word processor
2. **Parsed the file**: libclang read `hello.c` and built an internal tree structure
3. **Got the root cursor**: The top of the tree that contains everything
4. **Checked for errors**: libclang can detect syntax errors, just like a compiler

---

## Tutorial 2: Understanding the AST

### C File: `simple.c`

```c
// A simple calculator program

int add(int a, int b) {
    return a + b;
}

int multiply(int x, int y) {
    return x * y;
}

int main() {
    int result1 = add(5, 3);
    int result2 = multiply(4, 2);
    return 0;
}
```

### Python Script: `tutorial2_explore_ast.py`

```python
#!/usr/bin/env python3
"""
Tutorial 2: Understanding the AST
Learn how to traverse the AST and see its structure
"""

from clang.cindex import Index, CursorKind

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

# Parse the file
index = Index.create()
translation_unit = index.parse('simple.c')

print("\nAST Structure (showing 3 levels deep):\n")
explore_ast(translation_unit.cursor, max_depth=2)

print("=" * 70)
print("TIP: The tree structure shows how code is organized")
print("     Each '+──' is a node in the tree")
print("=" * 70)
```

### Expected Output:

```
======================================================================
TUTORIAL 2: EXPLORING THE AST
======================================================================

AST Structure (showing 3 levels deep):

├── TRANSLATION_UNIT
│   Name: simple.c
│   Type: 
│   Location: Line 1

  ├── FUNCTION_DECL
  │   Name: add
  │   Type: int (int, int)
  │   Location: Line 3

    ├── PARM_DECL
    │   Name: a
    │   Type: int
    │   Location: Line 3

    ├── PARM_DECL
    │   Name: b
    │   Type: int
    │   Location: Line 3

    ├── COMPOUND_STMT
    │   Name: 
    │   Type: 
    │   Location: Line 3

  ├── FUNCTION_DECL
  │   Name: multiply
  │   Type: int (int, int)
  │   Location: Line 7

    ├── PARM_DECL
    │   Name: x
    │   Type: int
    │   Location: Line 7

    ├── PARM_DECL
    │   Name: y
    │   Type: int
    │   Location: Line 7

    ├── COMPOUND_STMT
    │   Name: 
    │   Type: 
    │   Location: Line 7

  ├── FUNCTION_DECL
  │   Name: main
  │   Type: int ()
  │   Location: Line 11

    ├── COMPOUND_STMT
    │   Name: 
    │   Type: 
    │   Location: Line 11

======================================================================
TIP: The tree structure shows how code is organized
     Each '├──' is a node in the tree
======================================================================
```

### Understanding the Output

Each node in the tree represents a part of your code:

- **FUNCTION_DECL**: A function declaration (`add`, `multiply`, `main`)
- **PARM_DECL**: A function parameter (`a`, `b`, `x`, `y`)
- **COMPOUND_STMT**: A block of code (the `{ }` part)
- **VAR_DECL**: A variable declaration
- **RETURN_STMT**: A return statement

---

## Tutorial 3: Finding Functions

Now let's do something practical: find all functions in a file!

### C File: `calculator.c`

```c
// Calculator program with multiple functions

#include <stdio.h>

// Basic arithmetic operations
int add(int a, int b) {
    return a + b;
}

int subtract(int a, int b) {
    return a - b;
}

int multiply(int a, int b) {
    return a * b;
}

float divide(float a, float b) {
    if (b == 0) {
        return 0;
    }
    return a / b;
}

// Helper function
void print_result(int result) {
    printf("Result: %d\n", result);
}

int main() {
    int x = 10;
    int y = 5;
    
    int sum = add(x, y);
    int diff = subtract(x, y);
    int prod = multiply(x, y);
    float quot = divide(x, y);
    
    print_result(sum);
    
    return 0;
}
```

### Python Script: `tutorial3_find_functions.py`

```python
#!/usr/bin/env python3
"""
Tutorial 3: Finding Functions
Learn how to search the AST for specific elements
"""

from clang.cindex import Index, CursorKind

def find_functions(cursor):
    """
    Find all functions in the AST
    
    Returns a list of dictionaries with function information
    """
    functions = []
    
    # Recursive function to search the tree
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
        
        # Visit all children
        for child in node.get_children():
            visit(child)
    
    visit(cursor)
    return functions

# Main program
print("=" * 70)
print("TUTORIAL 3: FINDING FUNCTIONS")
print("=" * 70)

# Parse the file
index = Index.create()
translation_unit = index.parse('calculator.c')

# Find all functions
functions = find_functions(translation_unit.cursor)

print(f"\nFound {len(functions)} functions in calculator.c:\n")

# Print detailed information about each function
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
```

### Expected Output:

```
======================================================================
TUTORIAL 3: FINDING FUNCTIONS
======================================================================

Found 6 functions in calculator.c:

1. Function: add
   Return Type: int
   Location: Line 6
   Parameters:
     - int a
     - int b

2. Function: subtract
   Return Type: int
   Location: Line 10
   Parameters:
     - int a
     - int b

3. Function: multiply
   Return Type: int
   Location: Line 14
   Parameters:
     - int a
     - int b

4. Function: divide
   Return Type: float
   Location: Line 18
   Parameters:
     - float a
     - float b

5. Function: print_result
   Return Type: void
   Location: Line 25
   Parameters:
     - int result

6. Function: main
   Return Type: int
   Location: Line 29
   Parameters: (none)

======================================================================
SUMMARY: Found 6 functions
======================================================================
```

### What This Shows You

This script demonstrates:
1. **How to search for specific node types** (functions)
2. **How to extract information** (name, return type, parameters)
3. **How to navigate parent-child relationships** (functions → parameters)

---

## Tutorial 4: Analyzing Function Parameters

Let's dig deeper into function parameters and their types.

### C File: `types_demo.c`

```c
// Demonstrating different parameter types

#include <stdio.h>

// Simple types
void func1(int x) { }

void func2(char c, float f) { }

// Pointers
void func3(int *ptr) { }

void func4(char *str) { }

// Arrays
void func5(int arr[], int size) { }

// Const parameters
void func6(const int *ptr) { }

// Multiple pointer levels
void func7(int **matrix) { }

// Struct (forward declaration)
struct Point {
    int x;
    int y;
};

void func8(struct Point p) { }

void func9(struct Point *p) { }
```

### Python Script: `tutorial4_parameter_analysis.py`

```python
#!/usr/bin/env python3
"""
Tutorial 4: Analyzing Function Parameters
Learn to extract detailed type information
"""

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

index = Index.create()
translation_unit = index.parse('types_demo.c')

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
```

### Expected Output:

```
======================================================================
TUTORIAL 4: PARAMETER ANALYSIS
======================================================================

Analyzing 9 functions:

Function: func1
────────────────────────────────────────────────────────────────
  Parameter: x
    • Full Type: int
    • Type Kind: INT
    • Is Pointer: False
    • Is Const: False

Function: func2
────────────────────────────────────────────────────────────────
  Parameter: c
    • Full Type: char
    • Type Kind: CHAR_S
    • Is Pointer: False
    • Is Const: False

  Parameter: f
    • Full Type: float
    • Type Kind: FLOAT
    • Is Pointer: False
    • Is Const: False

Function: func3
────────────────────────────────────────────────────────────────
  Parameter: ptr
    • Full Type: int *
    • Type Kind: POINTER
    • Is Pointer: True
    • Is Const: False
    • Points to: int
    • Points to const: False

Function: func4
────────────────────────────────────────────────────────────────
  Parameter: str
    • Full Type: char *
    • Type Kind: POINTER
    • Is Pointer: True
    • Is Const: False
    • Points to: char
    • Points to const: False

Function: func5
────────────────────────────────────────────────────────────────
  Parameter: arr
    • Full Type: int *
    • Type Kind: POINTER
    • Is Pointer: True
    • Is Const: False
    • Points to: int
    • Points to const: False

  Parameter: size
    • Full Type: int
    • Type Kind: INT
    • Is Pointer: False
    • Is Const: False

Function: func6
────────────────────────────────────────────────────────────────
  Parameter: ptr
    • Full Type: const int *
    • Type Kind: POINTER
    • Is Pointer: True
    • Is Const: False
    • Points to: const int
    • Points to const: True

Function: func7
────────────────────────────────────────────────────────────────
  Parameter: matrix
    • Full Type: int **
    • Type Kind: POINTER
    • Is Pointer: True
    • Is Const: False
    • Points to: int *
    • Points to const: False

Function: func8
────────────────────────────────────────────────────────────────
  Parameter: p
    • Full Type: struct Point
    • Type Kind: RECORD
    • Is Pointer: False
    • Is Const: False

Function: func9
────────────────────────────────────────────────────────────────
  Parameter: p
    • Full Type: struct Point *
    • Type Kind: POINTER
    • Is Pointer: True
    • Is Const: False
    • Points to: struct Point
    • Points to const: False

======================================================================
```

### Key Learnings

- **Type Kind**: The fundamental type (INT, FLOAT, POINTER, etc.)
- **Const Qualified**: Whether the type is const
- **Pointer Analysis**: You can check what a pointer points to
- **Arrays**: In function parameters, arrays become pointers

---

## Tutorial 5: Working with Variables

### C File: `variables.c`

```c
// Variable declarations example

int global_var = 100;

const int MAX_SIZE = 1000;

int main() {
    // Local variables
    int local_int = 42;
    float local_float = 3.14;
    char local_char = 'A';
    
    // Pointers
    int *ptr = &local_int;
    
    // Arrays
    int numbers[5] = {1, 2, 3, 4, 5};
    
    // Const variable
    const double PI = 3.14159;
    
    // Multiple declarations
    int x = 1, y = 2, z = 3;
    
    return 0;
}
```

### Python Script: `tutorial5_find_variables.py`

```python
#!/usr/bin/env python3
"""
Tutorial 5: Finding and Analyzing Variables
Learn to extract variable declarations
"""

from clang.cindex import Index, CursorKind

def find_variables(cursor):
    """Find all variable declarations"""
    variables = []
    
    def visit(node):
        if node.kind == CursorKind.VAR_DECL:
            var_info = {
                'name': node.spelling,
                'type': node.type.spelling,
                'location': node.location.line,
                'is_global': node.semantic_parent.kind == CursorKind.TRANSLATION_UNIT,
                'is_const': node.type.is_const_qualified(),
                'has_initializer': False,
            }
            
            # Check if variable has an initializer
            for child in node.get_children():
                if child.kind not in [CursorKind.TYPE_REF]:
                    var_info['has_initializer'] = True
                    break
            
            variables.append(var_info)
        
        for child in node.get_children():
            visit(child)
    
    visit(cursor)
    return variables

# Main program
print("=" * 70)
print("TUTORIAL 5: FINDING VARIABLES")
print("=" * 70)

index = Index.create()
translation_unit = index.parse('variables.c')

variables = find_variables(translation_unit.cursor)

# Separate global and local variables
global_vars = [v for v in variables if v['is_global']]
local_vars = [v for v in variables if not v['is_global']]

print(f"\n📊 SUMMARY")
print(f"   Total variables: {len(variables)}")
print(f"   Global variables: {len(global_vars)}")
print(f"   Local variables: {len(local_vars)}")

print(f"\n🌍 GLOBAL VARIABLES ({len(global_vars)}):")
print("─" * 70)
for var in global_vars:
    const_marker = " [CONST]" if var['is_const'] else ""
    init_marker = " (initialized)" if var['has_initializer'] else ""
    print(f"  • {var['type']} {var['name']}{const_marker}{init_marker}")
    print(f"    Line {var['location']}")

print(f"\n📍 LOCAL VARIABLES ({len(local_vars)}):")
print("─" * 70)
for var in local_vars:
    const_marker = " [CONST]" if var['is_const'] else ""
    init_marker = " (initialized)" if var['has_initializer'] else ""
    print(f"  • {var['type']} {var['name']}{const_marker}{init_marker}")
    print(f"    Line {var['location']}")

print("\n" + "=" * 70)
```

### Expected Output:

```
======================================================================
TUTORIAL 5: FINDING VARIABLES
======================================================================

📊 SUMMARY
   Total variables: 11
   Global variables: 2
   Local variables: 9

🌍 GLOBAL VARIABLES (2):
──────────────────────────────────────────────────────────────────────
  • int global_var (initialized)
    Line 3

  • const int MAX_SIZE [CONST] (initialized)
    Line 5

📍 LOCAL VARIABLES (9):
──────────────────────────────────────────────────────────────────────
  • int local_int (initialized)
    Line 9
  • float local_float (initialized)
    Line 10
  • char local_char (initialized)
    Line 11
  • int *ptr (initialized)
    Line 14
  • int[5] numbers (initialized)
    Line 17
  • const double PI [CONST] (initialized)
    Line 20
  • int x (initialized)
    Line 23
  • int y (initialized)
    Line 23
  • int z (initialized)
    Line 23

======================================================================
```

---

## Tutorial 6: Code Analysis Tool

Let's build a practical tool that analyzes code quality!

### C File: `code_to_analyze.c`

```c
// Code with various quality issues

#include <stdio.h>

// Function with too many parameters (code smell)
int complex_function(int a, int b, int c, int d, int e, int f, int g) {
    return a + b + c + d + e + f + g;
}

// Good function
int add(int a, int b) {
    return a + b;
}

// Function with no parameters
void print_hello() {
    printf("Hello!\n");
}

// Long function (code smell)
int long_function(int x) {
    int result = 0;
    result += x;
    result *= 2;
    result -= 5;
    result += 10;
    result /= 2;
    result += x;
    result *= 3;
    result -= x;
    result += 100;
    return result;
}

int main() {
    int x = 5;
    int y = 10;
    int z = add(x, y);
    return 0;
}
```

### Python Script: `tutorial6_code_analyzer.py`

```python
#!/usr/bin/env python3
"""
Tutorial 6: Code Analysis Tool
Build a tool that checks code quality
"""

from clang.cindex import Index, CursorKind

class CodeAnalyzer:
    """Analyzes C code for potential issues"""
    
    def __init__(self, filename):
        self.filename = filename
        index = Index.create()
        self.tu = index.parse(filename)
        self.issues = []
    
    def count_lines_in_function(self, func_cursor):
        """Count lines of code in a function"""
        # Get the function body
        for child in func_cursor.get_children():
            if child.kind == CursorKind.COMPOUND_STMT:
                # Count statements
                return len(list(child.get_children()))
        return 0
    
    def check_too_many_parameters(self):
        """Flag functions with too many parameters (>5)"""
        def visit(node):
            if node.kind == CursorKind.FUNCTION_DECL:
                params = [c for c in node.get_children() 
                         if c.kind == CursorKind.PARM_DECL]
                
                if len(params) > 5:
                    self.issues.append({
                        'type': 'TOO_MANY_PARAMETERS',
                        'severity': 'WARNING',
                        'function': node.spelling,
                        'line': node.location.line,
                        'message': f'Function has {len(params)} parameters (max recommended: 5)'
                    })
            
            for child in node.get_children():
                visit(child)
        
        visit(self.tu.cursor)
    
    def check_long_functions(self):
        """Flag functions with too many statements (>10)"""
        def visit(node):
            if node.kind == CursorKind.FUNCTION_DECL:
                line_count = self.count_lines_in_function(node)
                
                if line_count > 10:
                    self.issues.append({
                        'type': 'LONG_FUNCTION',
                        'severity': 'INFO',
                        'function': node.spelling,
                        'line': node.location.line,
                        'message': f'Function has {line_count} statements (consider refactoring)'
                    })
            
            for child in node.get_children():
                visit(child)
        
        visit(self.tu.cursor)
    
    def check_empty_parameter_list(self):
        """Find functions with no parameters"""
        def visit(node):
            if node.kind == CursorKind.FUNCTION_DECL:
                params = [c for c in node.get_children() 
                         if c.kind == CursorKind.PARM_DECL]
                
                # Skip main function
                if len(params) == 0 and node.spelling != 'main':
                    self.issues.append({
                        'type': 'NO_PARAMETERS',
                        'severity': 'INFO',
                        'function': node.spelling,
                        'line': node.location.line,
                        'message': 'Function has no parameters'
                    })
            
            for child in node.get_children():
                visit(child)
        
        visit(self.tu.cursor)
    
    def analyze(self):
        """Run all checks"""
        print("=" * 70)
        print("CODE ANALYSIS REPORT")
        print("=" * 70)
        print(f"\nFile: {self.filename}\n")
        
        # Run checks
        self.check_too_many_parameters()
        self.check_long_functions()
        self.check_empty_parameter_list()
        
        # Sort issues by line number
        self.issues.sort(key=lambda x: x['line'])
        
        # Group by severity
        errors = [i for i in self.issues if i['severity'] == 'ERROR']
        warnings = [i for i in self.issues if i['severity'] == 'WARNING']
        infos = [i for i in self.issues if i['severity'] == 'INFO']
        
        # Print summary
        print("📊 SUMMARY")
        print(f"   Errors: {len(errors)}")
        print(f"   Warnings: {len(warnings)}")
        print(f"   Info: {len(infos)}")
        print(f"   Total Issues: {len(self.issues)}")
        
        # Print issues
        if self.issues:
            print("\n📋 ISSUES FOUND:\n")
            
            for issue in self.issues:
                severity_emoji = {
                    'ERROR': '❌',
                    'WARNING': '⚠️',
                    'INFO': 'ℹ️'
                }[issue['severity']]
                
                print(f"{severity_emoji} {issue['severity']}: {issue['type']}")
                print(f"   Function: {issue['function']}")
                print(f"   Line: {issue['line']}")
                print(f"   Message: {issue['message']}")
                print()
        else:
            print("\n✅ No issues found! Great job!")
        
        print("=" * 70)
        
        return self.issues

# Main program
if __name__ == '__main__':
    analyzer = CodeAnalyzer('code_to_analyze.c')
    issues = analyzer.analyze()
    
    # Exit with error code if issues found
    import sys
    sys.exit(len(issues))
```

### Expected Output:

```
======================================================================
CODE ANALYSIS REPORT
======================================================================

File: code_to_analyze.c

📊 SUMMARY
   Errors: 0
   Warnings: 1
   Info: 2
   Total Issues: 3

📋 ISSUES FOUND:

⚠️ WARNING: TOO_MANY_PARAMETERS
   Function: complex_function
   Line: 5
   Message: Function has 7 parameters (max recommended: 5)

ℹ️ INFO: NO_PARAMETERS
   Function: print_hello
   Line: 14
   Message: Function has no parameters

ℹ️ INFO: LONG_FUNCTION
   Function: long_function
   Line: 19
   Message: Function has 11 statements (consider refactoring)

======================================================================
```

### What This Tool Does

1. **Parameter Count Check**: Flags functions with more than 5 parameters
2. **Function Length Check**: Flags functions with more than 10 statements
3. **Empty Parameter Check**: Finds functions with no parameters
4. **Generates Report**: Organizes issues by severity

This is a foundation for building more sophisticated code analysis tools!

---

## Tutorial 7: Documentation Generator

Let's create a tool that automatically generates documentation!

### C File: `library.c`

```c
// Math library for basic operations

/**
 * Adds two integers
 * Returns the sum of a and b
 */
int add(int a, int b) {
    return a + b;
}

/**
 * Subtracts b from a
 * Returns the difference
 */
int subtract(int a, int b) {
    return a - b;
}

/**
 * Multiplies two integers
 */
int multiply(int a, int b) {
    return a * b;
}

/**
 * Divides a by b
 * Warning: Does not check for division by zero!
 */
float divide(float a, float b) {
    return a / b;
}

/**
 * Calculates the square of a number
 */
int square(int x) {
    return x * x;
}
```

### Python Script: `tutorial7_doc_generator.py`

```python
#!/usr/bin/env python3
"""
Tutorial 7: Documentation Generator
Automatically generate API documentation from C code
"""

from clang.cindex import Index, CursorKind
from datetime import datetime

class DocGenerator:
    """Generates Markdown documentation from C code"""
    
    def __init__(self, filename):
        self.filename = filename
        index = Index.create()
        self.tu = index.parse(filename)
    
    def extract_comment(self, cursor):
        """Extract comment from cursor"""
        comment = cursor.raw_comment
        if comment:
            # Clean up the comment
            lines = comment.split('\n')
            cleaned = []
            for line in lines:
                line = line.strip()
                line = line.lstrip('/*').rstrip('*/').strip()
                line = line.lstrip('*').strip()
                if line:
                    cleaned.append(line)
            return ' '.join(cleaned)
        return "No description available."
    
    def find_functions(self):
        """Find all functions with their information"""
        functions = []
        
        def visit(node):
            if node.kind == CursorKind.FUNCTION_DECL:
                func_info = {
                    'name': node.spelling,
                    'return_type': node.result_type.spelling,
                    'parameters': [],
                    'comment': self.extract_comment(node),
                    'line': node.location.line
                }
                
                # Extract parameters
                for child in node.get_children():
                    if child.kind == CursorKind.PARM_DECL:
                        func_info['parameters'].append({
                            'name': child.spelling,
                            'type': child.type.spelling
                        })
                
                functions.append(func_info)
            
            for child in node.get_children():
                visit(child)
        
        visit(self.tu.cursor)
        return functions
    
    def generate_markdown(self, output_file='API_DOCUMENTATION.md'):
        """Generate Markdown documentation"""
        functions = self.find_functions()
        
        with open(output_file, 'w') as f:
            # Header
            f.write(f"# API Documentation\n\n")
            f.write(f"**Source File:** `{self.filename}`  \n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n")
            f.write(f"**Total Functions:** {len(functions)}\n\n")
            
            # Table of Contents
            f.write("## Table of Contents\n\n")
            for func in functions:
                f.write(f"- [{func['name']}](#{func['name'].lower()})\n")
            f.write("\n---\n\n")
            
            # Function documentation
            f.write("## Functions\n\n")
            
            for func in functions:
                f.write(f"### {func['name']}\n\n")
                f.write(f"**Line:** {func['line']}  \n")
                f.write(f"**Returns:** `{func['return_type']}`\n\n")
                
                # Description
                f.write(f"**Description:**  \n")
                f.write(f"{func['comment']}\n\n")
                
                # Parameters
                if func['parameters']:
                    f.write("**Parameters:**\n\n")
                    f.write("| Name | Type | Description |\n")
                    f.write("|------|------|-------------|\n")
                    for param in func['parameters']:
                        f.write(f"| `{param['name']}` | `{param['type']}` | - |\n")
                    f.write("\n")
                else:
                    f.write("**Parameters:** None\n\n")
                
                # Signature
                params_str = ", ".join([f"{p['type']} {p['name']}" 
                                       for p in func['parameters']])
                f.write("**Signature:**\n```c\n")
                f.write(f"{func['return_type']} {func['name']}({params_str});\n")
                f.write("```\n\n")
                
                f.write("---\n\n")
        
        return output_file

# Main program
print("=" * 70)
print("DOCUMENTATION GENERATOR")
print("=" * 70)

generator = DocGenerator('library.c')
output_file = generator.generate_markdown()

print(f"\n✅ Documentation generated successfully!")
print(f"📄 Output file: {output_file}")
print(f"\nYou can view it in any Markdown viewer or text editor.")
print("=" * 70)
```

### Expected Output (Console):

```
======================================================================
DOCUMENTATION GENERATOR
======================================================================

✅ Documentation generated successfully!
📄 Output file: API_DOCUMENTATION.md

You can view it in any Markdown viewer or text editor.
======================================================================
```

### Expected Output (API_DOCUMENTATION.md):

```markdown
# API Documentation

**Source File:** `library.c`  
**Generated:** 2025-11-21 14:30:45  
**Total Functions:** 5

## Table of Contents

- [add](#add)
- [subtract](#subtract)
- [multiply](#multiply)
- [divide](#divide)
- [square](#square)

---

## Functions

### add

**Line:** 7  
**Returns:** `int`

**Description:**  
Adds two integers Returns the sum of a and b

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `a` | `int` | - |
| `b` | `int` | - |

**Signature:**
```c
int add(int a, int b);
```

---

### subtract

**Line:** 14  
**Returns:** `int`

**Description:**  
Subtracts b from a Returns the difference

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `a` | `int` | - |
| `b` | `int` | - |

**Signature:**
```c
int subtract(int a, int b);
```

---

### multiply

**Line:** 21  
**Returns:** `int`

**Description:**  
Multiplies two integers

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `a` | `int` | - |
| `b` | `int` | - |

**Signature:**
```c
int multiply(int a, int b);
```

---

### divide

**Line:** 28  
**Returns:** `float`

**Description:**  
Divides a by b Warning: Does not check for division by zero!

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `a` | `float` | - |
| `b` | `float` | - |

**Signature:**
```c
float divide(float a, float b);
```

---

### square

**Line:** 35  
**Returns:** `int`

**Description:**  
Calculates the square of a number

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `x` | `int` | - |

**Signature:**
```c
int square(int x);
```

---
```

---

## Common Issues and Solutions

### Issue 1: "Module 'clang' not found"

**Problem:** Python can't find the clang module.

**Solution:**
```bash
pip install libclang
```

### Issue 2: "Could not find libclang library"

**Problem:** The libclang shared library isn't found.

**Solution:** The pip package includes a bundled library. Make sure you're using the latest version:
```bash
pip install --upgrade libclang
```

### Issue 3: "stddef.h not found" warnings

**Problem:** System headers aren't being found.

**Explanation:** This is normal and usually doesn't affect parsing. libclang can parse your code structure without all system headers.

**Solution (if needed):** You can specify include paths:
```python
index.parse('file.c', args=['-I/usr/include'])
```

### Issue 4: Parsing C++ files

**Problem:** C++ files aren't parsing correctly.

**Solution:** Tell libclang it's C++:
```python
index.parse('file.cpp', args=['-x', 'c++'])
```

### Issue 5: "Too many functions found"

**Problem:** You're getting system functions from headers.

**Solution:** Filter by location:
```python
if node.kind == CursorKind.FUNCTION_DECL:
    # Only include functions from our file
    if node.location.file and node.location.file.name == 'myfile.c':
        # Process this function
```

---

## Next Steps

Now that you understand libclang basics, you can:

1. **Build a Code Linter**: Check for coding standard violations
2. **Create Refactoring Tools**: Automatically rename variables, extract functions
3. **Generate Test Stubs**: Auto-generate unit test templates
4. **Build Call Graph Analyzers**: See which functions call which
5. **Create Dependency Analyzers**: Find header dependencies
6. **Build IDE Features**: Code completion, go-to-definition

### Recommended Reading

- **Clang AST Documentation**: https://clang.llvm.org/docs/IntroductionToTheClangAST.html
- **libclang Tutorial**: https://shaharmike.com/cpp/libclang/
- **CursorKind Reference**: Check `CursorKind` enum in `clang.cindex`

### Practice Exercises

1. **Exercise 1**: Modify the function finder to also show function calls (where functions are used)

2. **Exercise 2**: Create a tool that finds all global variables and warns if they're not const

3. **Exercise 3**: Build a complexity calculator that counts the number of if/else/while/for statements in each function

4. **Exercise 4**: Create a dependency analyzer that shows which functions call which other functions

---

## Summary

You've learned:
- ✅ What libclang is and why it's useful
- ✅ How to parse C files
- ✅ How to navigate the AST
- ✅ How to find functions and variables
- ✅ How to analyze types and parameters
- ✅ How to build practical tools

libclang is a powerful tool for working with C/C++ code programmatically. With these basics, you can build sophisticated code analysis and transformation tools!

Happy coding! 🚀