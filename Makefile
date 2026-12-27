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
$(GEN)/say.inc: tools/data.py tools/font.py tools/pictures.py tools/large.py words/cards.txt words/readings.txt
	@mkdir -p $(GEN)
	python3 tools/data.py $(GEN)

$(ROM): $(SRC) $(GEN)/font.inc $(GEN)/say.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/esperon.lst -sbuild/esperon.sym
	@size=$$(wc -c < $@); if [ $$size -ne 32768 ]; then echo "FAIL: ROM is $$size bytes, not 32768"; exit 1; fi

test: $(ROM)
	python3 $(KIT)/tools/vendor.py --check .
	python3 tests/test_fair.py
	python3 tests/test_fortune.py
	python3 tests/test_game.py

clean:
	rm -rf build

.PHONY: all test clean
.DELETE_ON_ERROR:
