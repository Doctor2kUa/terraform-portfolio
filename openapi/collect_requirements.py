import os
import re
from pathlib import Path
from typing import Dict, Tuple


def parse_requirement_line(line: str) -> Tuple[str, str]:
    """
    Parses a dependency line and returns package name and full requirement string.

    Args:
        line: Line from requirements.txt

    Returns:
        Tuple containing (package_name, full_requirement_string)
    """
    # Remove comments and whitespace
    clean_line = line.split("#")[0].strip()

    if not clean_line:
        return "", ""

    # Find package name (before first version symbol or option)
    # Support various formats: package==1.0.0, package>=1.0.0, package[extra]>=1.0.0, git+https://...

    if clean_line.startswith("-e ") or clean_line.startswith("--editable "):
        # Editable install
        return clean_line, clean_line

    if (
        clean_line.startswith("git+")
        or clean_line.startswith("hg+")
        or clean_line.startswith("svn+")
        or clean_line.startswith("bzr+")
    ):
        # VCS install
        if "#egg=" in clean_line:
            egg_name = clean_line.split("#egg=")[-1].split("&")[0]
            package_name = egg_name.split("-")[0] if "-" in egg_name else egg_name
        else:
            # Try to extract name from URL
            package_name = clean_line.split("/")[-1].replace(".git", "")
        return package_name.lower(), clean_line

    # Regular packages
    # Remove extras in square brackets to determine package name
    package_part = re.split(r"[<>=!]", clean_line)[0]
    package_name = re.split(r"[\[\s]", package_part)[0]

    return package_name.lower(), clean_line


def collect_requirements(root_dir: str) -> Dict[str, str]:
    """
    Collects all requirements from subdirectories.

    Args:
        root_dir: Root directory for search

    Returns:
        Dictionary {package_name: requirement_string}
    """
    requirements = {}
    root_path = Path(root_dir)

    # Find all requirements.txt files
    for req_file in root_path.rglob("requirements.txt"):
        print(f"Processing: {req_file}")

        try:
            with open(req_file, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except UnicodeDecodeError:
            try:
                with open(req_file, "r", encoding="cp1251") as f:
                    lines = f.readlines()
            except Exception:
                print(f"Failed to read file: {req_file}")
                continue

        for line_num, line in enumerate(lines, 1):
            package_name, requirement_line = parse_requirement_line(line)

            if not package_name or not requirement_line:
                continue

            if package_name in requirements:
                if requirements[package_name] != requirement_line:
                    print(f"Version conflict for {package_name}:")
                    print(f"  Existing: {requirements[package_name]}")
                    print(f"  New: {requirement_line} (from {req_file}:{line_num})")
                    print(f"  Keeping existing version")
            else:
                requirements[package_name] = requirement_line
                print(f"  Added: {requirement_line}")

    return requirements


def write_combined_requirements(requirements: Dict[str, str], output_file: str):
    """
    Writes combined requirements to file.

    Args:
        requirements: Dictionary with requirements
        output_file: Path to output file
    """
    # Sort for readability
    sorted_requirements = sorted(requirements.values())

    with open(output_file, "w", encoding="utf-8") as f:
        f.write("# Combined requirements.txt file\n")
        f.write(f"# Contains {len(sorted_requirements)} unique packages\n\n")

        for requirement in sorted_requirements:
            f.write(f"{requirement}\n")


def main():
    """
    Main script function.
    """
    # Current directory as root (you can change to desired directory)
    root_directory = "."
    output_filename = "openapi/all_requirements.txt"

    print(f"Searching for requirements.txt files in: {os.path.abspath(root_directory)}")
    print("-" * 50)

    # Collect all requirements
    all_requirements = collect_requirements(root_directory)

    print("-" * 50)
    print(f"Found {len(all_requirements)} unique packages")

    if all_requirements:
        # Write combined file
        write_combined_requirements(all_requirements, output_filename)
        print(f"Combined file saved as: {output_filename}")

        # Show statistics
        print(f"\nStatistics:")
        print(f"- Total unique packages: {len(all_requirements)}")
        print(f"- File saved: {os.path.abspath(output_filename)}")
    else:
        print("No requirements.txt files found or all files are empty")


if __name__ == "__main__":
    main()
