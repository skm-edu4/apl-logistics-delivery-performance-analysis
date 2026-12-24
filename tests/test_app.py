"""Smoke test for the Streamlit dashboard using streamlit.testing.v1.AppTest."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app" / "app.py"

at = AppTest.from_file(str(APP), default_timeout=180)
at.run()

if at.exception:
    raise SystemExit(f"APP CRASHED:\n{at.exception}")

print("Initial render OK.")
print("Tabs:", [t.label for t in at.tabs])
print("Metrics:", len(at.metric), "| Dataframes:", len(at.dataframe),
      "| Charts (plotly):", len(at.get("plotly_chart")))

# AppTest executes the whole script, so every tab has already rendered above.
# Re-run with a filter change to prove the reactive path works.
at.sidebar.multiselect[0].set_value(["Same Day", "First Class"])
at.run()
if at.exception:
    raise SystemExit(f"FILTER CRASHED:\n{at.exception}")
print("Filter (shipping mode) OK — metrics:", len(at.metric),
      "charts:", len(at.get("plotly_chart")))

at.sidebar.multiselect[1].set_value(["Canada"])
at.run()
if at.exception:
    raise SystemExit(f"REGION FILTER CRASHED:\n{at.exception}")
print("Region filter OK — metrics:", len(at.metric))

at.sidebar.multiselect[4].set_value(["Zimbabwe"])
at.run()
if at.exception:
    raise SystemExit(f"EDGE FILTER CRASHED:\n{at.exception}")
print("Sparse filter OK — warning shown:", bool(at.warning),
      "| stopped cleanly:", bool(at.warning))

print("\nALL SMOKE TESTS PASSED")
