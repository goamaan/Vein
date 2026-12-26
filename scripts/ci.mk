# Add scheduling constraints only to the single-runner CI build.
include Makefile

.PHONY: ci-all
ci-all: ci-package

# Finish the inexpensive repository checks before starting any compiler.
language driver host-check budget-driver: rules

# The app and language checks use the root Blood store. The three
# drivers build in isolated directories and can use the other slot.
app: ci-language

# Both measurements need the machine to themselves. ci-package
# already waits for budgets before launching the smoke test.
# Schedule the full-LTO host build ahead of the shorter replay driver.
budgets: host-check ci-source
