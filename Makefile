.DEFAULT_GOAL := test
PYTHON ?= python3
.PHONY: test package validate-unity
test:
	$(PYTHON) tests/unity-sdk-profiles.py
	$(PYTHON) tests/unity-sdk-package.py
package:
	$(PYTHON) tools/package-unity-sdk.py
validate-unity:
	$(PYTHON) tools/validate-portable-sdk.py --project "$(PROJECT)"
