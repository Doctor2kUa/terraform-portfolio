import os
import subprocess

# Ограничиваемся только папкой develop_functions
root_dir = os.path.join(os.getcwd(), "develop_functions")

for dirpath, dirnames, filenames in os.walk(root_dir):
    if "tests" in dirnames:
        test_dir = os.path.join(dirpath, "tests")
        print(f"Running tests in {test_dir}")

        env = os.environ.copy()
        env["PYTHONPATH"] = "."

        subprocess.run(["pytest", test_dir], cwd=dirpath, env=env, check=True)
