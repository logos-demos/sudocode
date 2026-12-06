targets := build open clean help install develop uninstall

.PHONY: $(targets) pdf open-pdf
$(targets):
	$(MAKE) -C src $@

pdf open-pdf: open
