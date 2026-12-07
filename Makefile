# orrery's front door. No dependencies: cargo builds it, and on a Mac every
# build runs under tools/mem-guard.sh, which stops it before it takes the
# machine's memory.
#
#   make install                 ~/.local/bin/orrery; on a Mac also
#                                /Applications/Orrery.app, with the options
#                                it was last made with
#   make install OPTIONS='--operator paul --fleet grove --queue DIR ...'
#                                the same, with these options from now on
#   make uninstall               both
#   make sign-check              is the installed app signed by this Mac's
#                                identity (tools/mac-sign.sh), so that what
#                                macOS granted it survives the next install
#   make build / make test
#   make voice                   the narrator every film for YouTube is spoken
#                                in (tools/voice/setup.sh): espeak-ng, its own
#                                Python (1.4 GB), the models (650 MB), a test.
#   make voice-check             is it ready; the kit builders ask the same
#
# The game needs nothing: cargo builds it. The FILMS need the voice: no kit for
# YouTube is made without it (docs/film-directive.md, "The voice").

PREFIX  ?= $(HOME)/.local
CARGO   ?= cargo
OPTIONS ?=
GUARD    = $(shell [ "$$(uname -s)" = Darwin ] && echo "sh tools/mem-guard.sh")

.PHONY: all build test install uninstall sign-check voice voice-check help

all: build

help:
	@sed -n '1,21p' Makefile

build:
	$(GUARD) $(CARGO) build --release

test:
	$(GUARD) $(CARGO) test --release

install:
	@if [ "$$(uname -s)" = Darwin ]; then \
		PREFIX="$(PREFIX)" sh tools/mac-app.sh $(OPTIONS); \
	else \
		$(CARGO) build --release && mkdir -p "$(PREFIX)/bin" && \
		install -m 755 target/release/orrery "$(PREFIX)/bin/orrery" && \
		echo "installed $(PREFIX)/bin/orrery"; \
	fi

uninstall:
	@if [ "$$(uname -s)" = Darwin ]; then \
		PREFIX="$(PREFIX)" sh tools/mac-app.sh --uninstall; \
	else \
		rm -f "$(PREFIX)/bin/orrery" && echo "removed $(PREFIX)/bin/orrery"; \
	fi

sign-check:
	@sh tools/mac-sign.sh prove && sh tools/mac-sign.sh check

voice:
	@sh tools/voice/setup.sh

voice-check:
	@tools/voice/run check
