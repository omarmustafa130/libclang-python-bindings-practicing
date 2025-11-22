#!/usr/bin/env python3
"""
Setup and Test Script for libclang Python Tutorial
Tests your libclang installation and runs examples
"""

import sys
import os
import platform

def test_libclang_installation():
    """Test if libclang is properly installed"""
    print("=" * 70)
    print("TESTING LIBCLANG INSTALLATION")
    print("=" * 70)
    
    try:
        import clang.cindex
        print("✓ clang.cindex module imported successfully")
    except ImportError as e:
        print("✗ Failed to import clang.cindex")
        print(f"  Error: {e}")
        print("\nInstallation instructions:")
        print("  pip install libclang")
        return False
    
    # Try to find libclang library
    print("\nSearching for libclang library...")
    
    system = platform.system()
    possible_paths = []
    
    # Try to find bundled libclang from pip package first
    try:
        import clang.cindex
        clang_dir = os.path.dirname(clang.cindex.__file__)
        bundled_path = os.path.join(clang_dir, 'native', 'libclang.so')
        if os.path.exists(bundled_path):
            possible_paths.append(bundled_path)
    except:
        pass
    
    if system == 'Linux':
        possible_paths.extend([
            '/usr/lib/llvm-14/lib/libclang.so',
            '/usr/lib/llvm-15/lib/libclang.so',
            '/usr/lib/llvm-16/lib/libclang.so',
            '/usr/lib/llvm-17/lib/libclang.so',
            '/usr/lib/llvm-18/lib/libclang.so',
            '/usr/lib/x86_64-linux-gnu/libclang-14.so.1',
            '/usr/lib/x86_64-linux-gnu/libclang-15.so.1',
            '/usr/lib/x86_64-linux-gnu/libclang-16.so.1',
            '/usr/lib/libclang.so',
            '/usr/lib/libclang.so.1',
        ])
    elif system == 'Darwin':  # macOS
        possible_paths = [
            '/usr/local/opt/llvm/lib/libclang.dylib',
            '/opt/homebrew/opt/llvm/lib/libclang.dylib',
            '/Library/Developer/CommandLineTools/usr/lib/libclang.dylib',
        ]
    elif system == 'Windows':
        possible_paths = [
            r'C:\Program Files\LLVM\bin\libclang.dll',
            r'C:\Program Files (x86)\LLVM\bin\libclang.dll',
        ]
    
    found_path = None
    for path in possible_paths:
        if os.path.exists(path):
            found_path = path
            break
    
    if found_path:
        print(f"✓ Found libclang at: {found_path}")
        try:
            clang.cindex.Config.set_library_file(found_path)
            print(f"✓ Successfully configured libclang")
            
            # Try to get version if available
            try:
                if hasattr(clang.cindex, 'version'):
                    print(f"  Version: {clang.cindex.version}")
                else:
                    # Try alternative way to get version
                    import clang.cindex as ci
                    if hasattr(ci, 'conf') and hasattr(ci.conf, 'lib'):
                        try:
                            version_str = ci.conf.lib.clang_getClangVersion()
                            if hasattr(version_str, 'spelling'):
                                print(f"  Version: {version_str.spelling}")
                            else:
                                print(f"  Version: {version_str}")
                        except:
                            print("  Version: (unable to determine)")
            except Exception as e:
                print(f"  Version: (unable to determine - {e})")
            
            return True
        except Exception as e:
            print(f"✗ Failed to configure libclang: {e}")
            import traceback
            traceback.print_exc()
            return False
    else:
        print("✗ Could not find libclang library")
        print(f"\nSearched in:")
        for path in possible_paths:
            print(f"  - {path}")
        print("\nInstallation instructions:")
        if system == 'Linux':
            print("  Ubuntu/Debian: sudo apt-get install libclang-dev")
            print("  Fedora: sudo dnf install clang-devel")
        elif system == 'Darwin':
            print("  macOS: brew install llvm")
        elif system == 'Windows':
            print("  Download from: https://releases.llvm.org/")
        return False

def create_test_file():
    """Create a simple test C file"""
    test_code = """
#include <stdio.h>

// Simple test function
int add(int a, int b) {
    return a + b;
}

int main() {
    int result = add(5, 3);
    printf("Result: %d\\n", result);
    return 0;
}
"""
    
    with open('test.c', 'w') as f:
        f.write(test_code)
    
    return 'test.c'

def run_basic_test():
    """Run a basic parsing test"""
    print("\n" + "=" * 70)
    print("RUNNING BASIC PARSING TEST")
    print("=" * 70)
    
    try:
        from clang.cindex import Index, CursorKind
        
        # Create test file
        test_file = create_test_file()
        print(f"Created test file: {test_file}")
        
        # Parse it
        index = Index.create()
        tu = index.parse(test_file)
        
        print(f"✓ Successfully parsed {test_file}")
        
        # Find functions
        functions = []
        def find_functions(cursor):
            if cursor.kind == CursorKind.FUNCTION_DECL:
                functions.append(cursor.spelling)
            for child in cursor.get_children():
                find_functions(child)
        
        find_functions(tu.cursor)
        
        print(f"✓ Found {len(functions)} functions: {', '.join(functions)}")
        
        # Check diagnostics
        if tu.diagnostics:
            print("\nDiagnostics:")
            for diag in tu.diagnostics:
                print(f"  {diag.severity}: {diag.spelling}")
        else:
            print("✓ No parsing errors")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def show_examples():
    """Show available examples"""
    print("\n" + "=" * 70)
    print("AVAILABLE EXAMPLES")
    print("=" * 70)
    
    examples = [
        ("example_basic.py", "Basic parsing and AST traversal"),
        ("example_advanced.py", "Code analysis and metrics"),
        ("example_doc_generator.py", "Automatic documentation generation"),
    ]
    
    print("\nTo run examples:")
    for script, description in examples:
        if os.path.exists(script):
            print(f"  ✓ python {script}")
            print(f"    {description}")
        else:
            print(f"  ✗ {script} not found")
    
    print("\nTo view the complete tutorial:")
    if os.path.exists('libclang_tutorial.md'):
        print("  ✓ Open libclang_tutorial.md")
    else:
        print("  ✗ libclang_tutorial.md not found")

def main():
    """Main test function"""
    print("""
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║          libclang Python Tutorial - Setup & Test                   ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝
""")
    
    # Test installation
    if not test_libclang_installation():
        print("\n⚠ Please fix installation issues before continuing")
        return 1
    
    # Run basic test
    if not run_basic_test():
        print("\n⚠ Basic test failed")
        return 1
    
    # Show examples
    show_examples()
    
    print("\n" + "=" * 70)
    print("✓ ALL TESTS PASSED")
    print("=" * 70)
    print("\nYou're ready to start learning libclang!")
    print("Begin with: python example_basic.py")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())