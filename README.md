# hysteresis_gate_kit

A hysteresis gate for change detection: a boolean output that turns on when a reading meets a rise threshold and turns off when it meets a separate fall threshold. The gap between the two is a dead band where the output holds its previous value, which suppresses chattering when a noisy signal hovers near a single threshold.

## Usage

```python
from hysteresis_gate_kit import HysteresisGate

gate = HysteresisGate(rise_threshold=10.0, fall_threshold=5.0, initial_state=False)

assert gate.update(4.0) is False
assert gate.update(7.0) is False   # in the dead band, stays off
assert gate.update(11.0) is True
assert gate.update(6.0) is True    # in the dead band, stays on
assert gate.update(4.0) is False

gate.reset()                      # back to initial_state
```

The constructor exposes `rise_threshold` and `fall_threshold` as read-only properties. `update(reading)` returns the current boolean state. `reset()` restores the state set at construction.

## Why

This library exists for the case where a single threshold produces flapping output because the signal is noisy around it. Two thresholds and a dead band fix that with no filtering, no tunable coefficients, and no time dependence. The trade-off: the output can lag the underlying signal, and the dead band width is a parameter you must choose with the noise amplitude in mind.

## Edge cases

- `rise_threshold` must be strictly greater than `fall_threshold`. Equal or inverted values raise `ValueError` — a zero dead band is not hysteresis.
- Equality with a threshold counts as crossing it: `update(10.0)` with a rise threshold of `10.0` turns the gate on; `update(5.0)` with a fall threshold of `5.0` turns it off. The thresholds are decisive boundaries, not ambiguous points.
- `NaN` comparisons are unordered, so a `NaN` reading leaves the state unchanged. This is deliberate: rejecting `NaN` would require the caller to filter it anyway, and holding the previous state is the least surprising silent behaviour.
- Readings are coerced to `float`. Passing `int` thresholds or readings works; passing non-numeric types raises `ValueError`.

## Design notes

The window stores values eagerly rather than keeping running aggregates. Running
sums drift with floating point over long streams, and recomputing from a small
buffer is cheap enough that the drift is not worth the speed.

## Limitations

Values are coerced to floats, so very large integers lose precision. If you need
exact integer aggregates over a window, this is the wrong tool.

## Contributing

Issues and pull requests are welcome. Please keep the dependency list empty —
that constraint is the point of the project, not an oversight.

## Performance

The window keeps a bounded buffer, so `push` is constant time and memory does not
grow with the length of the stream. `peak` and `trough` are linear in the window
size, which is the trade that keeps `push` cheap.

