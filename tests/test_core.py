import math
import unittest

from hysteresis_gate_kit.core import HysteresisGate


class HysteresisGateTest(unittest.TestCase):

    def test_rises_above_rise_threshold(self):
        gate = HysteresisGate(10.0, 5.0)
        self.assertIs(gate.update(12.0), True)

    def test_falls_below_fall_threshold(self):
        gate = HysteresisGate(10.0, 5.0, initial_state=True)
        self.assertIs(gate.update(3.0), False)

    def test_in_dead_band_retains_on_state(self):
        gate = HysteresisGate(10.0, 5.0, initial_state=True)
        self.assertIs(gate.update(7.0), True)

    def test_in_dead_band_retains_off_state(self):
        gate = HysteresisGate(10.0, 5.0, initial_state=False)
        self.assertIs(gate.update(7.0), False)

    def test_rise_threshold_is_decisive(self):
        gate = HysteresisGate(10.0, 5.0)
        self.assertIs(gate.update(10.0), True)

    def test_fall_threshold_is_decisive(self):
        gate = HysteresisGate(10.0, 5.0, initial_state=True)
        self.assertIs(gate.update(5.0), False)

    def test_inverted_thresholds_raise(self):
        with self.assertRaises(ValueError):
            HysteresisGate(5.0, 10.0)

    def test_equal_thresholds_raise(self):
        with self.assertRaises(ValueError):
            HysteresisGate(7.0, 7.0)

    def test_zero_dead_band_raises(self):
        with self.assertRaises(ValueError):
            HysteresisGate(5.0, 5.0)

    def test_reset_returns_to_initial_state(self):
        gate = HysteresisGate(10.0, 5.0, initial_state=True)
        self.assertIs(gate.update(0.0), False)
        self.assertIs(gate.reset(), True)
        self.assertIs(gate.state, True)

    def test_reset_from_false_initial_state(self):
        gate = HysteresisGate(10.0, 5.0, initial_state=False)
        self.assertIs(gate.update(20.0), True)
        self.assertIs(gate.reset(), False)

    def test_thresholds_exposed_as_floats(self):
        gate = HysteresisGate(10, 5)
        self.assertEqual(gate.rise_threshold, 10.0)
        self.assertEqual(gate.fall_threshold, 5.0)
        self.assertIsInstance(gate.rise_threshold, float)
        self.assertIsInstance(gate.fall_threshold, float)

    def test_repr_contains_thresholds_and_initial(self):
        gate = HysteresisGate(10.0, 5.0, initial_state=True)
        text = repr(gate)
        self.assertIn("10.0", text)
        self.assertIn("5.0", text)
        self.assertIn("True", text)

    def test_full_chatter_scenario(self):
        gate = HysteresisGate(10.0, 5.0)
        self.assertIs(gate.update(4.0), False)
        self.assertIs(gate.update(6.0), False)
        self.assertIs(gate.update(9.0), False)
        self.assertIs(gate.update(11.0), True)
        self.assertIs(gate.update(6.0), True)
        self.assertIs(gate.update(4.0), False)
        self.assertIs(gate.update(7.0), False)
        self.assertIs(gate.update(6.0), False)
        self.assertIs(gate.update(10.0), True)
        self.assertIs(gate.update(6.0), True)

    def test_truthy_initial_state_normalised_to_bool(self):
        gate = HysteresisGate(10.0, 5.0, initial_state=1)
        self.assertIsInstance(gate.state, bool)
        self.assertIs(gate.state, True)

    def test_nan_is_unchanging_and_returns_current_state(self):
        gate = HysteresisGate(10.0, 5.0, initial_state=False)
        self.assertIs(gate.update(float("nan")), False)
        gate2 = HysteresisGate(10.0, 5.0, initial_state=True)
        self.assertIs(gate2.update(float("nan")), True)

    def test_rising_then_nan_then_falling(self):
        gate = HysteresisGate(10.0, 5.0)
        self.assertIs(gate.update(15.0), True)
        self.assertIs(gate.update(float("nan")), True)
        self.assertIs(gate.update(3.0), False)

    def test_nan_only_sequence(self):
        gate = HysteresisGate(10.0, 5.0, initial_state=False)
        self.assertIs(gate.update(float("nan")), False)
        self.assertIs(gate.update(float("nan")), False)


if __name__ == "__main__":
    unittest.main()
