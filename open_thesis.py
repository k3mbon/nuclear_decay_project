# This is a Python script designed to automatically open the generated thesis PDF file.

# We bring in necessary tools:
import os # This helps us interact with the operating system, like checking if a file exists.
import subprocess # This allows us to run other programs or commands from our script.
import sys # This gives us access to system-specific parameters and functions, like checking the operating system type.

def open_pdf():
    # This function tries to open the thesis PDF file.
    """Open the thesis PDF file"""
    pdf_file = "thesis.pdf" # We define the name of our PDF file.
    
    # First, we check if the PDF file actually exists in the same folder as this script.
    if not os.path.exists(pdf_file):
        print(f"❌ {pdf_file} not found!") # If it's not there, we print an error message.
        return False # And we tell the program that we couldn't open it.
    
    try:
        # We try to open the file, but how we do it depends on your computer's operating system.
        # If you're on Windows...
        if sys.platform.startswith('win'):
            os.startfile(pdf_file) # ...we use a special Windows command to open the file.
        # If you're on a Mac (macOS)...
        elif sys.platform.startswith('darwin'):
            subprocess.run(['open', pdf_file]) # ...we use the 'open' command, which is common on Macs.
        # If you're on Linux (or anything else)...
        else:
            subprocess.run(['xdg-open', pdf_file]) # ...we use 'xdg-open', a common command for opening files on Linux.
        
        print(f"✅ Opening {pdf_file}...") # If everything goes well, we print a success message.
        return True # And we tell the program that we successfully opened it.
        
    except Exception as e:
        # If something goes wrong (like the PDF viewer isn't working), we catch the error.
        print(f"❌ Could not open PDF: {e}") # We print an error message with details about what went wrong.
        print(f"💡 Please manually open: {os.path.abspath(pdf_file)}") # We also give a helpful tip to open it manually.
        return False # And we tell the program that we couldn't open it.

# This part makes sure that the `open_pdf()` function runs when you execute this script directly.
if __name__ == "__main__":
    print("=== Opening Thesis PDF ===") # We print a little header to show what the script is doing.
    open_pdf() # Finally, we call our function to open the PDF.
