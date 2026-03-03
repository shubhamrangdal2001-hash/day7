"""
Developer Onboarding Check Script.

Run this script inside an active virtual environment to verify
that your development setup is correctly configured.
"""

import sys
import os
import subprocess


def check_python_version():
    """Check if Python version is 3.10 or higher.

    Returns:
        tuple: (bool status, str message)
    """
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    if version.major >= 3 and version.minor >= 10:
        return True, f"Python version: {version_str} (>= 3.10 required)"
    return False, f"Python version: {version_str} (WARNING: requires >= 3.10)"


def check_virtual_env():
    """Check if script is running inside a virtual environment.

    Returns:
        tuple: (bool status, str message)
    """
    in_venv = sys.prefix != sys.base_prefix
    if in_venv:
        env_name = os.path.basename(sys.prefix)
        return True, f"Virtual environment: Active ({env_name})"
    return False, "Virtual environment: NOT active (ERROR: run inside a venv)"


def check_package_installed(package_name):
    """Check if a specific package is installed by importing it.

    Args:
        package_name (str): Name of the package to check.

    Returns:
        tuple: (bool status, str message)
    """
    try:
        mod = __import__(package_name)
        version = getattr(mod, "__version__", "unknown")
        return True, f"{package_name} installed: version {version}"
    except ImportError:
        return False, f"{package_name}: NOT FOUND"


def check_internet_connectivity():
    """Test internet connectivity by hitting a known URL.

    Returns:
        tuple: (bool status, str message)
    """
    try:
        import requests  # pylint: disable=import-outside-toplevel

        response = requests.get("https://www.google.com", timeout=5)
        if response.status_code == 200:
            return True, "Internet connectivity: OK"
        return False, f"Internet connectivity: FAILED (status {response.status_code})"
    except Exception:  # pylint: disable=broad-except
        return False, "Internet connectivity: FAILED (no network)"


def list_installed_packages():
    """Return a formatted list of all installed packages and versions.

    Returns:
        str: Output from pip list command.
    """
    result = subprocess.run(
        [sys.executable, "-m", "pip", "list", "--format=columns"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def generate_report(results):
    """Generate a summary report with PASS/FAIL for each check.

    Args:
        results (list): List of (bool, str) tuples from each check.

    Returns:
        str: Formatted report string.
    """
    lines = ["=== Developer Onboarding Check ===\n"]
    passed = 0
    for status, message in results:
        tag = "[PASS]" if status else "[FAIL]"
        lines.append(f"{tag} {message}")
        if status:
            passed += 1
    lines.append("\n---")
    total = len(results)
    symbol = "✓" if passed == total else "✗"
    lines.append(f"Result: {passed}/{total} checks passed {symbol}")
    return "\n".join(lines)


def save_report(report_text, filename="setup_report.txt"):
    """Save the generated report to a text file.

    Args:
        report_text (str): The report content to save.
        filename (str): Target filename.

    Returns:
        str: The filename where report was saved.
    """
    with open(filename, "w", encoding="utf-8") as file:
        file.write(report_text)
    return filename


def main():
    """Run all onboarding checks and save the report."""
    results = []

    results.append(check_python_version())
    results.append(check_virtual_env())
    results.append(check_package_installed("pylint"))
    results.append(check_package_installed("black"))
    results.append(check_internet_connectivity())
    results.append(check_package_installed("numpy"))

    report = generate_report(results)
    print(report)

    saved_path = save_report(report)
    print(f"\nReport saved to: {saved_path}")

    print("\n--- All Installed Packages ---")
    print(list_installed_packages())


if __name__ == "__main__":
    main()
