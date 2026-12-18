# Process Replay Studio

Replay case event logs on an activity map and inspect elapsed time between events. Test a hypothetical reduction in outgoing intervals from one activity.

## Run

```bash
python3 app.py
```

Open http://127.0.0.1:8765 and select **Load example**. Choose a case, press **Play**, and use the scenario controls to compare median and p90 durations.

## Input

CSV columns are `case_id,activity,timestamp`. Timestamps must include a timezone, such as `2026-01-01T09:00:00Z`. The prototype accepts up to 3,000 events and 12 distinct activities.

## Method and limitations

Events are sorted per case. Each interval runs from one event to the next and can include waiting, work or data gaps. The scenario reduces all outgoing intervals from the selected activity by the chosen percentage. It is an assumption, not a causal forecast. Tied timestamps retain input order. Incomplete cases can distort results.

## Tests

```bash
python3 -m unittest -v
```

The example is fictional. See [PRODUCT_PLAN.md](PRODUCT_PLAN.md) for validation plans. No license has been selected for the application code.
