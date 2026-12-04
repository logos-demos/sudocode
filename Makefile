PREFIX ?= /usr/local

DICTIONARY := $(DESTDIR)$(PREFIX)/share/dict/sudocode
DOC_DIR := $(DESTDIR)$(PREFIX)/share/doc/sudocode
DOC := $(DOC_DIR)/README.md
SOURCE := $(CURDIR)/usr/share/dict
README := $(CURDIR)/README.md

.DEFAULT_GOAL := help
.PHONY: help install develop uninstall clean copy-dictionary link-dictionary remove-dictionary

help:
	@printf '%s\n' 'make install | develop | uninstall | clean [PREFIX=/usr/local]'

install: copy-dictionary
	@mkdir -p "$(DOC_DIR)"
	@rm -f "$(DOC)"
	@install -m 644 "$(README)" "$(DOC)"

develop: link-dictionary
	@mkdir -p "$(DOC_DIR)"
	@rm -f "$(DOC)"
	@ln -s "$(README)" "$(DOC)"

uninstall: remove-dictionary
	@rm -f "$(DOC)"
	@rmdir "$(DOC_DIR)" 2>/dev/null || :

clean:
	@:

copy-dictionary:
	@test -d "$(SOURCE)" && test -f "$(README)"
	@test ! -L "$(DICTIONARY)" || unlink "$(DICTIONARY)"
	@mkdir -p "$(DICTIONARY)"
	@cp -R "$(SOURCE)/." "$(DICTIONARY)/"

link-dictionary:
	@test -z "$(DESTDIR)" || { echo 'make develop requires an empty DESTDIR' >&2; exit 2; }
	@test -d "$(SOURCE)" && test -f "$(README)"
	@if [ -L "$(DICTIONARY)" ] || [ -d "$(DICTIONARY)" ]; then $(MAKE) remove-dictionary; fi
	@mkdir -p "$(PREFIX)/share/dict"
	@test ! -e "$(DICTIONARY)" || { echo 'dictionary directory contains local files' >&2; exit 2; }
	@ln -s "$(SOURCE)" "$(DICTIONARY)"

remove-dictionary:
	@if [ -L "$(DICTIONARY)" ]; then unlink "$(DICTIONARY)"; \
	elif [ -d "$(DICTIONARY)" ]; then \
	    cd "$(SOURCE)" && find . \( -type f -o -type l \) -exec sh -c '\
	        destination=$$1; shift; \
	        for file do unlink "$$destination/$$file" 2>/dev/null || :; done' sh "$(DICTIONARY)" {} +; \
	    find "$(DICTIONARY)" -depth -type d -exec rmdir {} \; 2>/dev/null || :; \
	fi
