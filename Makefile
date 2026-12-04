targets := build open clean help install develop uninstall

.PHONY: $(targets)
$(targets):
	$(MAKE) -C src $@
