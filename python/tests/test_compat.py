import subprocess
import sys


def test_works_without_pkg_resources():
    # Simulate a setuptools release that no longer ships pkg_resources.
    code = (
        "import sys; sys.modules['pkg_resources'] = None\n"
        "from x_agent_kit import weighted_length\n"
        "assert weighted_length('🚀') == 2\n"
        "assert weighted_length('https://example.com/a/b/c/d/e/f') == 23\n"
    )
    subprocess.run([sys.executable, "-c", code], check=True)
