# Live Plugins And Terminal

This repo now includes a provider-agnostic plugin rack under [plugins](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/plugins) and a terminal-style operator surface at [TerminalView.vue](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/apps/web/src/views/TerminalView.vue).

## What It Adds

- real market-data adapters that can be swapped without changing the runtime core
- a local paper broker for safe execution rehearsal
- a terminal overview that condenses live candles into orbit states, cycle memory, phase, anomaly pressure, and operator cues
- plugin health so feeds can be treated differently from local demo scaffolding

## Included Plugins

- `demo-market-data`
  deterministic local data for development and regression tests
- `coinbase-public`
  live public crypto candles and ticker data
- `alpha-vantage`
  stock and ETF data adapter, best with `ALPHAVANTAGE_API_KEY`
- `paper-broker`
  local paper-trading execution plugin with durable state

## Plugin Layout

Each plugin lives in its own folder with a manifest:

- `plugins/<kind>/<plugin-id>/plugin.json`
- `plugins/<kind>/<plugin-id>/provider.py`

The manifest declares:

- plugin id, kind, version, description
- auth mode
- capabilities
- default symbols
- config fields
- Python module path and class name

The runtime discovers those manifests through [registry.py](C:/Users/bradl/OneDrive/Documents/GitHub/orbital-engine/apps/api/src/orbit_api/plugins/registry.py) and loads each provider dynamically.

## Terminal Workflow

1. Bootstrap the repo with `npm run bootstrap`
2. Start the API with `npm run run:api`
3. Start the web app with `npm run run:web`
4. Open the Terminal page in the UI
5. Choose a market-data plugin and execution plugin
6. Enter symbols and timeframe
7. Refresh the terminal
8. Review condensed substrate cards before sending any paper order

## How The Substrate Is Used Live

The terminal does not stop at raw candles or overlays.

For each live symbol it:

- fetches bars from the selected plugin
- converts closes into discrete state symbols
- extracts prefix and terminal cycle
- estimates anomaly pressure
- computes a compression ratio from raw states to compact orbit memory
- generates a cautious operator cue for paper execution

That means the UI is using the framework as a working substrate, not just as a passive benchmark layer.

## Configuration Notes

`coinbase-public`:

- no credentials required
- good default for crypto terminal use in this repo

`alpha-vantage`:

- set `ALPHAVANTAGE_API_KEY` in your environment before starting the API
- without a key it falls back to demo-mode behavior and is best for lightweight testing

`paper-broker`:

- state is written under `data/artifacts/plugins/paper-broker/state.json`
- it is intentionally local and paper-only

## Extension Pattern

To add another feed or broker:

1. Create a new folder under `plugins/market_data/` or `plugins/execution/`
2. Add `plugin.json`
3. Implement `provider.py`
4. Expose the right methods for the plugin kind
5. Restart the API

The runtime core remains unchanged because plugin loading is adapter-driven.
