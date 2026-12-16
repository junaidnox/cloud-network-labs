# Local verification

Python 3.12.16 on Windows ran 5 tests. Bandit 1.8.6 reported zero medium or high severity findings across 2 Python files. The scan covers the Python sources listed below. Cloud configuration and live permissions require separate validation.

```text
test_empty_allowlist (test_review.Boundaries.test_empty_allowlist) ... ok
test_fixture (test_review.Boundaries.test_fixture) ... ok
test_privileged_container (test_review.Boundaries.test_privileged_container) ... ok
test_source_and_port (test_review.Boundaries.test_source_and_port) ... ok
test_unrestricted_source (test_review.Boundaries.test_unrestricted_source) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.019s

OK
```

## Reproduce the scan

```sh
python -m pip install bandit==1.8.6
python -m bandit -ll review.py test_review.py
```

Terraform 1.12.2 validated the configuration and passed the orders_boundary mock test. A local provider override used the AWS 5.100.0 Windows package after verifying its SHA-256 against HashiCorp’s published checksums. No live infrastructure was deployed.
