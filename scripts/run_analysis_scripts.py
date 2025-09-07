#!/usr/bin/env python3
"""
Run all analysis     scripts = [
        'predict_missing_parameters.py',
        'uncertainty_quantification.py', 
        'time_series_forecasting.py',
        'statistical_analysis.py',
        'comparative_analysis.py',
        'results_synthesis.py'
    ] in sequence
"""

import subprocess
import sys
import os

def run_script(script_name):
    """Run a Python script and handle errors"""
    print(f"\n{'='*50}")
    print(f"Running {script_name}...")
    print(f"{'='*50}")
    
    try:
        result = subprocess.run([sys.executable, script_name], 
                              cwd=os.path.dirname(os.path.abspath(__file__)),
                              capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print(f"✅ {script_name} completed successfully!")
            if result.stdout:
                print("Output:", result.stdout)
        else:
            print(f"❌ {script_name} failed with exit code {result.returncode}")
            if result.stderr:
                print("Error:", result.stderr)
            if result.stdout:
                print("Output:", result.stdout)
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print(f"⏰ {script_name} timed out after 5 minutes")
        return False
    except Exception as e:
        print(f"💥 Error running {script_name}: {str(e)}")
        return False

def main():
    """Run all analysis scripts"""
    print("Nuclear Decay Analysis Scripts Runner")
    print("====================================")
    
    # List of scripts to run
    scripts = [
        "half_life_analysis.py",
        "predict_missing_parameters.py",
        "uncertainty_quantification.py", 
        "time_series_forecasting.py",
        "statistical_analysis.py",
        "comparative_analysis.py",
        "results_synthesis.py"
    ]
    
    results = {}
    
    for script in scripts:
        success = run_script(script)
        results[script] = success
    
    # Summary
    print(f"\n{'='*50}")
    print("SUMMARY")
    print(f"{'='*50}")
    
    for script, success in results.items():
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"{script:<35} {status}")
    
    total_success = sum(results.values())
    total_scripts = len(scripts)
    
    print(f"\nCompleted {total_success}/{total_scripts} scripts successfully")
    
    if total_success == total_scripts:
        print("🎉 All analysis scripts completed successfully!")
    else:
        print("⚠️ Some scripts failed. Check the output above for details.")

if __name__ == "__main__":
    main()
