PACKAGE := we-the-nameless/sudocode
DATA := share/doc/sudocode/README.md

# A standalone checkout can bootstrap the common package targets.
PREFIX ?= /usr/local
GIT_ROOT ?= https://github.com
PORTS_SOURCE ?= $(abspath ../..)
PORTS_CACHE ?= $(if $(XDG_CACHE_HOME),$(XDG_CACHE_HOME),$(HOME)/.cache)/new-world
LORD_PACKAGE := $(firstword $(wildcard $(PORTS_SOURCE)/thedynamiclinker/lord/package.mk $(PREFIX)/lib/new-world/package.mk))
ifeq ($(LORD_PACKAGE)$(filter-out help clean,$(MAKECMDGOALS)),)
.DEFAULT_GOAL := help
.PHONY: help clean
help:
	@printf '%s\n' 'make install | develop | uninstall | clean [PREFIX=/usr/local]'
clean:
	@:
else
ifeq ($(LORD_PACKAGE),)
LORD_PACKAGE := $(PORTS_CACHE)/thedynamiclinker/lord/package.mk
$(LORD_PACKAGE):
	@set -eu; parent="$(PORTS_CACHE)/thedynamiclinker"; mkdir -p "$$parent"; \
	    lock="$$parent/lord.lock"; attempts=0; \
	    until mkdir "$$lock" 2>/dev/null; do \
	        test ! -f "$@" || exit 0; attempts=$$((attempts + 1)); \
	        test "$$attempts" -lt 60 || { echo "port: waiting for $$lock" >&2; exit 2; }; \
	        sleep 1; \
	    done; \
	    stage=; trap 'test -z "$$stage" || rm -rf "$$stage"; rmdir "$$lock"' 0; \
	    test ! -f "$@" || exit 0; test ! -e "$$parent/lord"; test ! -L "$$parent/lord"; \
	    stage=$$(mktemp -d "$$parent/.lord.XXXXXXXX"); \
	    git clone -- "$(GIT_ROOT)/thedynamiclinker/lord" "$$stage/source"; \
	    test -f "$$stage/source/package.mk"; mv "$$stage/source" "$$parent/lord"
endif
include $(LORD_PACKAGE)
endif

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
	@test ! -e "$(DICT)" || { echo 'dictionary directory contains local files' >&2; exit 2; }
	@ln -s "$(SOURCE)" "$(DICT)"

remove-dictionary:
	@if [ -L "$(DICT)" ]; then unlink "$(DICT)"; \
	elif [ -d "$(DICT)" ]; then \
	    cd "$(SOURCE)" && find . -type f -exec sh -c 'dst=$$1; shift; for file do unlink "$$dst/$$file" 2>/dev/null || :; done' sh "$(DICT)" {} +; \
	    find "$(DICT)" -depth -type d -exec rmdir {} \; 2>/dev/null || :; \
	fi
