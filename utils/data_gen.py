"""
Test data generation helpers.
"""

from datetime import datetime
from faker import Faker

_fake = Faker()


def unique_project_name(prefix: str = "AutoTest") -> str:
    """Generate a unique project name using a timestamp suffix."""
    ts = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"{prefix}_{ts}"


def random_description() -> str:
    """Generate a short random description paragraph."""
    return _fake.paragraph(nb_sentences=2)


def random_email() -> str:
    return _fake.email()


def get_upload_file_path() -> str:
    """Return absolute path to the small test upload file."""
    import os
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "tests", "fixtures", "test_upload.txt")
