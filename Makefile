# ESPERON for the Atari 2600. `make` builds the cartridge; `make test` checks it.
# The framework is the lab kit, copied into kit/: see kit/KIT.md.
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
KIT := kit
ROM := build/esperon.bin
GEN := build/gen
SRC := $(wildcard src/*.asm src/*.inc $(KIT)/src/*.inc)

all: $(ROM)

$(GEN)/font.inc: tools/font.py $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	python3 tools/font.py $@
$(GEN)/say.inc: tools/data.py tools/font.py tools/pictures.py tools/large.py tools/qr.py words/cards.txt words/readings.txt tools/ink.py
	@mkdir -p $(GEN)
	python3 tools/data.py $(GEN)

$(GEN)/how_pic.inc: tools/how.py tools/font.py words/how.txt
	@mkdir -p $(GEN)
	python3 tools/how.py $@

$(GEN)/title_say.inc: tools/title.py tools/data.py tools/font.py tools/ink.py
	@mkdir -p $(GEN)
	python3 tools/title.py $(GEN)

$(ROM): $(SRC) $(GEN)/font.inc $(GEN)/say.inc $(GEN)/how_pic.inc $(GEN)/title_say.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/esperon.lst -sbuild/esperon.sym
	@size=$$(wc -c < $@); if [ $$size -ne 65536 ]; then echo "FAIL: ROM is $$size bytes, not 65536"; exit 1; fi

test: $(ROM)
	python3 $(KIT)/tools/vendor.py --check .
	python3 tests/test_fair.py
	python3 tests/test_title.py
	python3 tests/test_fortune.py
	python3 tests/test_game.py
	python3 tests/test_how.py
	python3 tests/test_ink.py

# The web page's copies of the cartridge, its words and pictures, the things to print, and its document pages.
# Needs Pillow, Node, pandoc, Chrome, pdftoppm and the studio's landing-kit beside this folder.
site: $(ROM)
	cp $(ROM) downloads/esperon.bin
	cp $(ROM) site/esperon.bin
	python3 tools/web_data.py
	node tests/test_report.mjs
	python3 tools/compose_print.py site/print
	python3 tools/deck.py site/print
	python3 tools/booklet.py
	node ../landing-kit/pages.mjs
	node ../landing-kit/pages.mjs check

clean:
	rm -rf build

.PHONY: all test site clean
.DELETE_ON_ERROR:
