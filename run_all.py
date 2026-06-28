import subprocess
import sys
import os

def run_script(script_path):
    print(f"\n=========================================================")
    print(f" RUNNING: {script_path}")
    print(f"=========================================================\n")
    
    # Use the current Python interpreter to run the scripts
    result = subprocess.run([sys.executable, script_path], capture_output=False, text=True)
    
    if result.returncode == 0:
        print(f"\n[SUCCESS] {script_path} completed successfully.")
        return True
    else:
        print(f"\n[FAILED] {script_path} failed with return code {result.returncode}.")
        return False

def main():
    print("=========================================================")
    print("    WEEK 1 ASSIGNMENT: MASTER RUNNER ORCHESTRATOR        ")
    print("=========================================================")
    
    scripts = [
        "task1_python_oop/oop_solution.py",
        "task2_numpy/numpy_solution.py",
        "task3_pandas/pandas_solution.py",
        "task4_apis/api_collector.py",
        "task5_sql/db_integration.py",
        "mini_project/main.py"
    ]
    
    status = {}
    for script in scripts:
        # Check if file exists before running
        if os.path.exists(script):
            success = run_script(script)
            status[script] = "SUCCESS" if success else "FAILED"
        else:
            print(f"\n[WARN] File {script} not found!")
            status[script] = "NOT FOUND"
            
    print("\n=========================================================")
    print("                EXECUTION SUMMARY REPORT                 ")
    print("=========================================================")
    for script, state in status.items():
        icon = "[OK]  " if state == "SUCCESS" else "[FAIL]" if state == "FAILED" else "[WARN]"
        print(f" {icon} {script:<40} : {state}")
    print("=========================================================")

if __name__ == "__main__":
    main()
