PREFIX ?= /usr/local
DOCDIR := $(DESTDIR)$(PREFIX)/share/doc/sudocode

.PHONY: install
install:
	install -d "$(DOCDIR)"
	install -m 644 README.md "$(DOCDIR)/README.md"
