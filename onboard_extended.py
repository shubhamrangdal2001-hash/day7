"""
Developer Onboarding Check Script — Extended Version (Part B).

Supports:
    --verbose : shows extra detail and per-check timing
    --fix     : auto-installs any missing packages

Usage:
    python onboard_extended.py
    python onboard_extended.py --verbose
    python onboard_extended.py --fix
    python onboard_extended.py --verbose --fix
"""

import sys
import os
import subprocess
import time
import argparse
import shutil

# ─────────────────────────────────────────────
# STEP 1 — ARGUMENT PARSER (argparse module)
# ─────────────────────────────────────────────


def parse_arguments():
    """Parse command-line arguments.

    Returns:
        argparse.Namespace: Object with verbose and fix attributes.
    """
    parser = argparse.ArgumentParser(
        description="Developer Environment Onboarding Checker"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show extra detail and per-check timing",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Automatically install any missing packages",
    )
    return parser.parse_args()


# ─────────────────────────────────────────────
# STEP 2 — ALL CHECK FUNCTIONS
# ─────────────────────────────────────────────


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
    """Check if running inside a virtual environment.

    Returns:
        tuple: (bool status, str message)
    """
    in_venv = sys.prefix != sys.base_prefix
    if in_venv:
        env_name = os.path.basename(sys.prefix)
        return True, f"Virtual environment: Active ({env_name})"
    return False, "Virtual environment: NOT active (ERROR: run inside a venv)"


def check_package_installed(package_name, auto_fix=False):
    """Check if a package is installed. Optionally install if missing.

    Args:
        package_name (str): Name of the package to check.
        auto_fix (bool): If True, install package if missing.

    Returns:
        tuple: (bool status, str message)
    """
    try:
        mod = __import__(package_name)
        version = getattr(mod, "__version__", "unknown")
        return True, f"{package_name} installed: version {version}"
    except ImportError:
        if auto_fix:
            print(f"  --> [FIX] '{package_name}' not found. Installing...")
            subprocess.run(
                [sys.executable, "-m", "pip", "install", package_name],
                check=False,
                capture_output=True,
            )
            try:
                mod = __import__(package_name)
                version = getattr(mod, "__version__", "unknown")
                return True, f"{package_name} installed after fix: version {version}"
            except ImportError:
                return False, f"{package_name}: FAILED to install automatically"
        return False, f"{package_name}: NOT FOUND (use --fix to auto-install)"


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


def check_disk_space(min_gb=1.0):
    """Check available disk space and warn if below minimum.

    Uses shutil.disk_usage() to get free space.
    Converts bytes to GB by dividing by 1024 ** 3.

    Args:
        min_gb (float): Minimum required free space in GB.

    Returns:
        tuple: (bool status, str message)
    """
    path = "C:/" if sys.platform == "win32" else "/"
    usage = shutil.disk_usage(path)

    free_gb = usage.free / (1024**3)
    total_gb = usage.total / (1024**3)
    used_gb = usage.used / (1024**3)

    detail = (
        f"{free_gb:.1f} GB free / "
        f"{total_gb:.1f} GB total / "
        f"{used_gb:.1f} GB used"
    )

    if free_gb >= min_gb:
        return True, f"Disk space: {detail}"
    return (
        False,
        f"Disk space: WARNING only {free_gb:.1f} GB free (< {min_gb} GB required)",
    )


def list_installed_packages():
    """Return formatted list of all installed packages.

    Returns:
        str: Output of pip list command.
    """
    result = subprocess.run(
        [sys.executable, "-m", "pip", "list", "--format=columns"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


# ─────────────────────────────────────────────
# STEP 3 — TIMING WRAPPER (time module)
# ─────────────────────────────────────────────


def run_check_timed(func, *args):
    """Run a check function and measure how long it takes.

    Records time before and after using time.time().
    Elapsed = end time minus start time (in seconds).

    Args:
        func (callable): Check function to run.
        *args: Arguments to pass into the function.

    Returns:
        tuple: (bool status, str message, float elapsed_seconds)
    """
    start = time.time()
    status, message = func(*args)
    elapsed = time.time() - start
    return status, message, elapsed


# ─────────────────────────────────────────────
# STEP 4 — REPORT FUNCTIONS
# ─────────────────────────────────────────────


def generate_report(results, total_time, verbose=False):
    """Build the final summary report string.

    Args:
        results (list): List of (bool, str, float) tuples.
        total_time (float): Total script run time in seconds.
        verbose (bool): Whether to show timing per check.

    Returns:
        str: Formatted report.
    """
    lines = ["=== Developer Onboarding Check ===\n"]
    passed = 0

    for status, message, elapsed in results:
        tag = "[PASS]" if status else "[FAIL]"
        timing = f"  ({elapsed * 1000:.1f}ms)" if verbose else ""
        lines.append(f"{tag} {message}{timing}")
        if status:
            passed += 1

    total = len(results)
    symbol = "✓" if passed == total else "✗"

    lines.append("\n---")
    lines.append(f"Result: {passed}/{total} checks passed {symbol}")
    lines.append(f"Total execution time: {total_time:.3f} seconds")
    return "\n".join(lines)


def save_report(report_text, filename="setup_report.txt"):
    """Save the report to a text file.

    Args:
        report_text (str): Report content to save.
        filename (str): Target filename.

    Returns:
        str: Filename where report was saved.
    """
    with open(filename, "w", encoding="utf-8") as file:
        file.write(report_text)
    return filename


# ─────────────────────────────────────────────
# STEP 5 — MAIN FUNCTION
# ─────────────────────────────────────────────


def main():
    """Run all onboarding checks with optional verbose and fix flags."""
    args = parse_arguments()

    # Show active modes
    if args.verbose:
        print(">> Verbose mode ON — showing timing per check")
    if args.fix:
        print(">> Fix mode ON — will auto-install missing packages")
    if args.verbose or args.fix:
        print()

    # Start total timer
    overall_start = time.time()
    results = []

    # Run all checks
    results.append(run_check_timed(check_python_version))
    results.append(run_check_timed(check_virtual_env))
    results.append(run_check_timed(check_package_installed, "pylint", args.fix))
    results.append(run_check_timed(check_package_installed, "black", args.fix))
    results.append(run_check_timed(check_internet_connectivity))
    results.append(run_check_timed(check_package_installed, "numpy", args.fix))
    results.append(run_check_timed(check_disk_space))

    # Stop total timer
    total_time = time.time() - overall_start

    # Generate and print report
    report = generate_report(results, total_time, verbose=args.verbose)
    print(report)

    # Save report to file
    saved_path = save_report(report)
    print(f"\nReport saved to: {saved_path}")

    # Show all installed packages only in verbose mode
    if args.verbose:
        print("\n--- All Installed Packages ---")
        print(list_installed_packages())


if __name__ == "__main__":
    main()
