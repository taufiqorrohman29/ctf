SAGE ?= sage

.PHONY: up down logs run-local solve-local lint dist gen-instance

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f --tail=200

run-local:
	python3 -u src/chall.py

solve-local:
	$(SAGE) solve/solve.sage --host 127.0.0.1 --port 531 --count 26

lint:
	python3 -m py_compile src/chall.py src/crypto_core.py

gen-instance:
	python3 src/generate_instance.py \
		--flag 'RAMADHANCTF{sahur_signer_nonce_bocor_lattice_jebol}' \
		--seed 'ramadhanctf-sahur-signer-v1' \
		--tail-bits 40 \
		--max-sign 30 \
		--out private/instance.env

dist:
	cd dist && zip -r sahur_signer_player_dist.zip README_player.txt
