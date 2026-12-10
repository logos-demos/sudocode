targets := build open short ebook clean help install develop uninstall
print-targets := cover publish publish-kdp
cover-path = $(if $($(1)),$(1)="$(if $(filter /%,$($(1))),,$(CURDIR)/)$($(1))")

.PHONY: $(targets) $(print-targets) pdf open-pdf
$(targets):
	$(MAKE) -C src $@

$(print-targets):
	$(MAKE) -C src $@ $(call cover-path,COVER_INTERIOR) $(call cover-path,COVER_OUTPUT)

pdf open-pdf: open
