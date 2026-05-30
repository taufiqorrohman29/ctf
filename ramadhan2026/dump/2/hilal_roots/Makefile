PYTHON ?= python3
SAGE ?= sage
BODY ?= ramadhan_root_26work
BITS ?= 640
E ?= 3

.PHONY: generate generate-random solve clean

generate:
	$(PYTHON) src/generate_instance.py \
		--bits $(BITS) \
		--e $(E) \
		--body-len $$(printf "%s" "$(BODY)" | wc -c) \
		--flag-body "$(BODY)" \
		--output-dist dist/chall.txt \
		--output-private private/instance.json \
		--output-flag private/flag.txt

generate-random:
	$(PYTHON) src/generate_instance.py \
		--bits $(BITS) \
		--e $(E) \
		--body-len 20 \
		--output-dist dist/chall.txt \
		--output-private private/instance.json \
		--output-flag private/flag.txt

solve:
	$(SAGE) solve/solve.sage dist/chall.txt

clean:
	rm -f dist/chall.txt private/instance.json private/flag.txt
