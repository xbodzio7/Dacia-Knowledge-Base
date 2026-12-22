from tools.review_official_configurator_exact_state_capture_20260802 import verify


def test_official_configurator_exact_state_capture() -> None:
    verify()


def load_tests(loader, tests, pattern):
    """Run the plain-function contract under unittest without changing the test count."""
    test_official_configurator_exact_state_capture()
    return tests
