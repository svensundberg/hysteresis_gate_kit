"""Hysteresis gate for change detection with separate rise and fall thresholds.

The gate holds a boolean state. A reading above the rise threshold flips it on;
a reading below the fall threshold flips it off. Readings inside the dead band
keep the previous state, which suppresses chattering when the signal is noisy
near a threshold.
"""


class HysteresisGate:
    """A stateful gate with separate on/off thresholds.

    ``rise_threshold`` must be strictly greater than ``fall_threshold``. A zero
    or negative dead band would not provide hysteresis; it is rejected so
    callers fail early rather than discovering a chattering gate in the field.
    """

    __slots__ = ("_rise_threshold", "_fall_threshold", "_state", "_initial")

    def __init__(self, rise_threshold, fall_threshold, *, initial_state=False):
        """Initialise the gate.

        ``initial_state`` is keyword-only to make its nature obvious at call
        sites: the gate starts in a chosen state, not whatever a default
        reading happens to produce.
        """
        rise_threshold = float(rise_threshold)
        fall_threshold = float(fall_threshold)

        if rise_threshold <= fall_threshold:
            raise ValueError(
                "rise_threshold must be strictly greater than "
                "fall_threshold"
            )

        initial_state = bool(initial_state)

        self._rise_threshold = rise_threshold
        self._fall_threshold = fall_threshold
        self._initial = initial_state
        self._state = initial_state

    @property
    def rise_threshold(self):
        return self._rise_threshold

    @property
    def fall_threshold(self):
        return self._fall_threshold

    @property
    def state(self):
        """Current boolean output state."""
        return self._state

    def update(self, reading):
        """Apply a reading and return the current state.

        A reading >= rise_threshold turns the gate on. A reading <=
        fall_threshold turns it off. Readings strictly inside the band leave
        the state unchanged. Equality with a threshold counts as crossing it,
        so the thresholds themselves act as decisive boundaries rather than
        ambiguous points.
        """
        reading = float(reading)

        if reading >= self._rise_threshold:
            self._state = True
        elif reading <= self._fall_threshold:
            self._state = False
        # else: inside the dead band — state is retained by design.

        return self._state

    def reset(self):
        """Reset the gate to its configured initial state."""
        self._state = self._initial
        return self._state

    def __repr__(self):
        return (
            "HysteresisGate(rise_threshold={!r}, fall_threshold={!r}, "
            "initial_state={!r})"
        ).format(
            self._rise_threshold, self._fall_threshold, self._initial
        )
