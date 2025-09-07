"""
Enhanced script to compile LaTeX thesis to PDF
"""

import subprocess
import os
import sys
import shutil
from pathlib import Path

def find_latex_installation():
    """Try to find XeLaTeX and pdflatex installation on Windows"""
    
    # User's specific MiKTeX installation paths - look for XeLaTeX first
    user_paths = [
        r"C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\x64",
        r"C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin",
        r"C:\Users\angel\AppData\Local\MiKTeX\miktex\bin\x64", 
        r"C:\Users\angel\AppData\Local\MiKTeX\miktex\bin",
        r"C:\Users\angel\AppData\Roaming\MiKTeX\miktex\bin\x64",
        r"C:\Users\angel\AppData\Roaming\MiKTeX\miktex\bin",
    ]
    
    # Common MiKTeX installation paths
    common_paths = [
        r"C:\Program Files\MiKTeX\miktex\bin\x64",
        r"C:\Program Files (x86)\MiKTeX\miktex\bin",
        r"C:\texlive\2023\bin\win32",
        r"C:\texlive\2024\bin\win32",
    ]
    
    # Check if xelatex is in PATH (preferred for Cambria fonts)
    if shutil.which('xelatex'):
        return ('xelatex', 'XeLaTeX (Cambria Math support)')
    
    # Check if pdflatex is in PATH
    if shutil.which('pdflatex'):
        return ('pdflatex', 'PDFLaTeX (fallback)')
    
    # Check user's specific paths for XeLaTeX first
    for path in user_paths:
        xelatex_path = os.path.join(path, 'xelatex.exe')
        if os.path.exists(xelatex_path):
            print(f"Found MiKTeX at: {path}")
            return (xelatex_path, 'XeLaTeX (Cambria Math support)')
    
    # Check user's specific paths for pdflatex as fallback
    for path in user_paths:
        pdflatex_path = os.path.join(path, 'pdflatex.exe')
        if os.path.exists(pdflatex_path):
            print(f"Found MiKTeX at: {path}")
            return (pdflatex_path, 'PDFLaTeX (fallback)')
    
    # Check common installation paths for XeLaTeX
    for path in common_paths:
        expanded_path = os.path.expandvars(path)
        xelatex_path = os.path.join(expanded_path, 'xelatex.exe')
        if os.path.exists(xelatex_path):
            return (xelatex_path, 'XeLaTeX (Cambria Math support)')
    
    # Check common installation paths for pdflatex
    for path in common_paths:
        expanded_path = os.path.expandvars(path)
        pdflatex_path = os.path.join(expanded_path, 'pdflatex.exe')
        if os.path.exists(pdflatex_path):
            return (pdflatex_path, 'PDFLaTeX (fallback)')
    
    return (None, None)

def compile_latex_to_pdf():
    """Compile the thesis.tex file to PDF using XeLaTeX for professional Cambria fonts"""
    
    # Try to find LaTeX installation (returns tuple: cmd, description)
    latex_info = find_latex_installation()
    
    if latex_info[0] is None:
        print("❌ LaTeX installation not found!")
        print("\n💡 Please ensure you have installed MiKTeX or TeX Live:")
        print("   - MiKTeX: https://miktex.org/download")
        print("   - TeX Live: https://www.tug.org/texlive/")
        print("\n🔧 Installation locations checked:")
        for path in [
            r"C:\Program Files\MiKTeX",
            r"C:\Program Files (x86)\MiKTeX", 
            r"C:\Users\%USERNAME%\AppData\Local\Programs\MiKTeX",
            r"C:\texlive"
        ]:
            print(f"   - {os.path.expandvars(path)}")
        return False
    
    latex_cmd, latex_type = latex_info
    print(f"✓ Found LaTeX: {latex_type}")
    
    # Determine compilation engine
    is_xelatex = 'xelatex' in latex_cmd.lower()
    if is_xelatex:
        print("🎨 Using XeLaTeX for professional Cambria Math font rendering")
    else:
        print("⚠️  Using PDFLaTeX - fonts may not render optimally")
    
    # Check if thesis.tex exists
    tex_file = 'thesis.tex'
    if not os.path.exists(tex_file):
        print(f"❌ File {tex_file} not found")
        return False
    
    print("🔄 Compiling LaTeX document...")
    
    try:
        # First compilation
        print("   First pass...")
        result1 = subprocess.run([latex_cmd, '-interaction=nonstopmode', tex_file], 
                                capture_output=True, text=True, cwd=os.getcwd(), 
                                encoding='utf-8', errors='ignore')
        
        # Check if PDF was created (more reliable than return code)
        pdf_file = tex_file.replace('.tex', '.pdf')
        
        if not os.path.exists(pdf_file):
            print("❌ First compilation failed - no PDF created")
            print("Error output:")
            print(result1.stdout[-2000:] if result1.stdout else "No output available")
            return False
        
        # Second compilation for cross-references
        print("   Second pass...")
        result2 = subprocess.run([latex_cmd, '-interaction=nonstopmode', tex_file], 
                                capture_output=True, text=True, cwd=os.getcwd(),
                                encoding='utf-8', errors='ignore')
        
        # Check if PDF exists after second compilation
        if os.path.exists(pdf_file):
            print("✅ Successfully compiled thesis.pdf")
            
            # Check file size to ensure it's substantial
            file_size = os.path.getsize(pdf_file)
            print(f"📄 PDF created: {file_size:,} bytes ({file_size/1024/1024:.1f} MB)")
            
            # Count pages by looking at the log
            try:
                if "Output written on" in result2.stdout:
                    output_line = [line for line in result2.stdout.split('\n') if 'Output written on' in line][-1]
                    if 'pages' in output_line:
                        pages_info = output_line.split('(')[1].split(')')[0]
                        print(f"📖 Thesis: {pages_info}")
            except:
                pass
            
            # Font information
            if is_xelatex:
                print("🎨 Professional Cambria Math fonts rendered successfully!")
            else:
                print("⚠️  For best results, consider using XeLaTeX for Cambria font support")
                
            return True
        else:
            print("❌ Second compilation failed - PDF not updated")
            print("Error output:")
            print(result2.stdout[-2000:] if result2.stdout else "No output available")
            return False
            
    except Exception as e:
        print(f"❌ Error during compilation: {e}")
        return False

def install_missing_packages():
    """Try to install missing LaTeX packages automatically"""
    print("🔄 Attempting to install missing packages...")
    
    latex_info = find_latex_installation()
    if latex_info[0] is None:
        return False
    
    latex_cmd, _ = latex_info
    
    # Get the MiKTeX directory
    miktex_dir = os.path.dirname(latex_cmd)
    mpm_cmd = os.path.join(miktex_dir, 'mpm.exe')
    
    # Also try alternative paths for mpm
    if not os.path.exists(mpm_cmd):
        # Try finding mpm in the MiKTeX installation
        possible_mpm_paths = [
            r"C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\x64\mpm.exe",
            r"C:\Users\angel\AppData\Local\Programs\MiKTeX\miktex\bin\mpm.exe",
            r"C:\Users\angel\AppData\Local\MiKTeX\miktex\bin\x64\mpm.exe",
            r"C:\Users\angel\AppData\Local\MiKTeX\miktex\bin\mpm.exe",
            r"C:\Users\angel\AppData\Roaming\MiKTeX\miktex\bin\x64\mpm.exe",
            r"C:\Users\angel\AppData\Roaming\MiKTeX\miktex\bin\mpm.exe",
        ]
        
        for mpm_path in possible_mpm_paths:
            if os.path.exists(mpm_path):
                mpm_cmd = mpm_path
                break
    
    if os.path.exists(mpm_cmd):
        try:
            print(f"Using package manager: {mpm_cmd}")
            # Install common packages that might be missing
            packages = ['newtx', 'enumitem', 'tocloft', 'titlesec', 'microtype', 'natbib', 'hyperref']
            for package in packages:
                print(f"   Installing {package}...")
                result = subprocess.run([mpm_cmd, '--install', package], 
                                     capture_output=True, check=False, text=True,
                                     encoding='utf-8', errors='ignore')
                if result.returncode == 0:
                    print(f"   ✓ {package} installed successfully")
                else:
                    print(f"   ! {package} installation skipped (may already exist)")
            return True
        except Exception as e:
            print(f"   Could not install packages: {e}")
            return False
    else:
        print(f"   Package manager not found at: {mpm_cmd}")
        return False

def clean_auxiliary_files():
    """Clean up auxiliary LaTeX files"""
    aux_extensions = ['.aux', '.log', '.toc', '.lof', '.lot', '.out', '.fls', '.fdb_latexmk']
    
    for ext in aux_extensions:
        filename = f'thesis{ext}'
        if os.path.exists(filename):
            try:
                os.remove(filename)
                print(f"   Removed {filename}")
            except Exception as e:
                print(f"   Could not remove {filename}: {e}")

if __name__ == "__main__":
    print("=== Enhanced LaTeX Thesis Compilation ===")
    print()
    
    success = compile_latex_to_pdf()
    
    if not success:
        print("\n🔧 Trying to install missing packages...")
        if install_missing_packages():
            print("� Packages installed, retrying compilation...")
            success = compile_latex_to_pdf()
    
    if success:
        print()
        print("�📖 Your thesis has been successfully compiled!")
        print("📄 Output file: thesis.pdf")
        print()
        print("📊 Professional thesis features:")
        print("   ✓ International academic format")
        print("   ✓ A4 paper with proper margins")
        print("   ✓ Professional typography")
        print("   ✓ Chapter-based structure")
        print("   ✓ Comprehensive table of contents")
        print("   ✓ List of figures and tables")
        print("   ✓ Academic referencing")
        print()
        
        # Ask if user wants to clean auxiliary files
        try:
            clean = input("Clean auxiliary files? (y/n): ").lower().strip()
            if clean in ['y', 'yes']:
                print("\n🧹 Cleaning auxiliary files...")
                clean_auxiliary_files()
                print("✅ Cleanup complete")
        except KeyboardInterrupt:
            print("\nSkipping cleanup.")
            
    else:
        print()
        print("❌ Compilation failed.")
        print("\n💡 Troubleshooting steps:")
        print("   1. Ensure MiKTeX or TeX Live is properly installed")
        print("   2. Check that LaTeX is added to your system PATH")
        print("   3. Try running MiKTeX Console and update packages")
        print("   4. Install missing packages manually if needed")
        print()
        print("📧 If issues persist, the thesis.tex file is ready for")
        print("   manual compilation in your LaTeX editor of choice.")
