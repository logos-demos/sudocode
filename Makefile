PACKAGE := we-the-nameless/sudocode
DATA := share/doc/sudocode/README.md

# A standalone checkout can bootstrap the common package targets.
PREFIX ?= /usr/local
GIT_ROOT ?= https://github.com
PORTS_SOURCE ?= $(abspath ../..)
PORTS_CACHE ?= $(if $(XDG_CACHE_HOME),$(XDG_CACHE_HOME),$(HOME)/.cache)/new-world
LORD_PACKAGE := $(firstword $(wildcard $(PORTS_SOURCE)/thedynamiclinker/lord/package.mk $(PREFIX)/lib/new-world/package.mk))
ifeq ($(LORD_PACKAGE),)
LORD_PACKAGE := $(PORTS_CACHE)/thedynamiclinker/lord/package.mk
$(LORD_PACKAGE):
	@set -eu; parent="$(PORTS_CACHE)/thedynamiclinker"; mkdir -p "$$parent"; \
	    stage=$$(mktemp -d "$$parent/.lord.XXXXXXXX"); trap 'rm -rf "$$stage"' 0; \
	    git clone -- "$(GIT_ROOT)/thedynamiclinker/lord" "$$stage/source"; \
	    test -f "$$stage/source/package.mk"; \
	    mv -T "$$stage/source" "$$parent/lord" || test -f "$@"
endif
include $(LORD_PACKAGE)

DICT := $(DESTDIR)$(PREFIX)/share/dict/sudocode
SOURCE := $(CURDIR)/usr/share/dict
.PHONY: copy-dictionary link-dictionary remove-dictionary
install: copy-dictionary
develop: link-dictionary
uninstall: remove-dictionary

copy-dictionary:
	@test ! -L "$(DICT)" || unlink "$(DICT)"
	@mkdir -p "$(DICT)"
	@cp -R "$(SOURCE)/." "$(DICT)/"

link-dictionary:
	@test -z "$(DESTDIR)" || exit 2
	@test ! -L "$(DICT)" || unlink "$(DICT)"
	@if [ -d "$(DICT)" ]; then $(MAKE) remove-dictionary; fi
	@mkdir -p "$(dir $(DICT))"
	@ln -sT "$(SOURCE)" "$(DICT)"

remove-dictionary:
	@if [ -L "$(DICT)" ]; then unlink "$(DICT)"; \
	elif [ -d "$(DICT)" ]; then \
	    cd "$(SOURCE)" && find . -type f -exec sh -c 'dst=$$1; shift; for file do unlink "$$dst/$$file" 2>/dev/null || :; done' sh "$(DICT)" {} +; \
	    find "$(DICT)" -depth -type d -exec rmdir {} \; 2>/dev/null || :; \
	fi
