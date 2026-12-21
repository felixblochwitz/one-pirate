GAME := one_pirate
WEB_APP := one-pirate
MATH := math
WEB := web
DIST := dist
PY := $(CURDIR)/$(MATH)/env/bin/python

RGS_PORT := 3010
PLAY_URL := http://localhost:3001/?sessionID=local&rgs_url=localhost:$(RGS_PORT)&lang=en&currency=USD

.PHONY: setup math-setup web-setup optimizer sims mock-rgs web-dev play web-build package clean-dist

setup: math-setup web-setup optimizer

math-setup:
	cd $(MATH) && uv venv --python 3.12 env && grep -v '^-e ' requirements.txt > /tmp/one-pirate-req.txt && uv pip install --python env/bin/python -r /tmp/one-pirate-req.txt -e .

web-setup:
	cd $(WEB) && pnpm install

optimizer:
	cd $(MATH)/optimization_program && cargo build --release

# Simulate books/lookup tables (set run_optimization in run.py to also optimise RTP)
sims:
	cd $(MATH) && $(PY) games/$(GAME)/run.py

# Local RGS serving outcomes from math/games/$(GAME)/library/publish_files
mock-rgs:
	$(PY) tools/mock_rgs.py --game $(GAME) --port $(RGS_PORT)

web-dev:
	cd $(WEB) && pnpm turbo run dev --filter=$(WEB_APP)

# Mock RGS + dev server; then open $(PLAY_URL)
play:
	@echo "Open: $(PLAY_URL)"
	$(MAKE) -j2 mock-rgs web-dev

web-build:
	cd $(WEB) && pnpm turbo run build --filter=$(WEB_APP)

# Collect everything needed for the Stake Engine upload in dist/
package: web-build
	rm -rf $(DIST) && mkdir -p $(DIST)/math $(DIST)/frontend
	cp $(MATH)/games/$(GAME)/library/publish_files/* $(DIST)/math/
	cp -r $(WEB)/apps/$(WEB_APP)/build/. $(DIST)/frontend/
	@echo "Upload dist/math (math files) and dist/frontend (front end) in the Stake Engine studio."

clean-dist:
	rm -rf $(DIST)
