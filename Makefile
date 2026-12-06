targets := build open clean help install develop uninstall

.PHONY: $(targets) pdf open-pdf
$(targets):
	$(MAKE) -C src $@

pdf:
	$(MAKE) -C src build-pdf

open-pdf: open
