"""Regression checks for the zero-state substitution and finite horizon clock."""

import sys
from hashlib import sha256
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

import audit_partial as audit
import compare_starts as starts
import run_analysis as model

ZERO = (F(0),) * 4
BENCHMARK = F(4, 25), F(3, 25), F(1, 10), F(3, 5)


class TableInputTests(TestCase):
    def test_sweep_cell_keeps_types_and_exact_fraction(self):
        key, params = next(audit.design(False))
        row = {"phi_index": key[0], **audit.scan(*params)}
        row["epsilon"] = audit.fraction_record(F(row["epsilon"]))
        self.assertEqual(row["persistent_entry"]["0.05"], 1)
        entries = row["persistent_entry"]
        flags = row["agreement"]["1"]
        changes = [
            {"phi_index": True},
            {"epsilon": {**row["epsilon"], "numerator": 100}},
            {"agreement": {**row["agreement"], "1": {**flags, "0.05": int(flags["0.05"])}}},
        ]
        changes.extend(
            {"persistent_entry": {**entries, "0.05": bad}} for bad in (True, 1.0, "1")
        )
        with patch.object(audit, "design", return_value=[(key, params)]):
            self.assertEqual(audit.audit_surface([row], grid=False)["cells"], 1)
            for change in changes:
                with self.subTest(change=change), self.assertRaises(ValueError):
                    audit.audit_surface([{**row, **change}], grid=False)

    def test_ambiguous_grid(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "grid.json"
            for text in ('{"entries":{"0.05":5,"0.05":1}}', '{"value":NaN}'):
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    audit.read_table(path)

    def test_reference_mismatch_precedes_calculation_and_export(self):
        with TemporaryDirectory() as folder:
            ref = Path(folder) / "reference.json"
            out = Path(folder) / "starts.csv"
            ref.write_bytes(b"{}\n")
            args = ["compare_starts.py", "--corrected", str(ref), "--csv", str(out)]
            with patch.object(sys, "argv", args), patch.object(starts, "calculate") as run:
                with self.assertRaisesRegex(ValueError, "make audit-partial"):
                    starts.main()
                run.assert_not_called()
            self.assertFalse(out.exists())

            # A known first input must never let an incorrect second input through.
            digest = sha256(ref.read_bytes()).hexdigest()
            args.extend(["--original", str(ref)])
            with (
                patch.object(starts, "CORRECTED", digest),
                patch.object(sys, "argv", args),
                patch.object(starts, "calculate") as run,
            ):
                with self.assertRaisesRegex(ValueError, "v1.0.2"):
                    starts.main()
                run.assert_not_called()
            self.assertFalse(out.exists())


class PartialMapTests(TestCase):
    def test_first_and_second_vectors(self):
        # A shift of the signal loading alone would leave q inconsistent.
        expected = (
            (F(35, 103), F(68, 103), F(16, 103), -F(136, 515)),
            (F(1095, 2251), F(1156, 2251), F(112, 2251), -F(2312, 11255)),
        )
        self.assertEqual(model.partial_closed(*BENCHMARK, 0), ("START_ZERO", ZERO))
        state = ZERO
        for k, vector in enumerate(expected, 1):
            direct = model.partial_map(state, *BENCHMARK)
            self.assertEqual(direct, ("DEFINED", vector))
            self.assertEqual(model.partial_closed(*BENCHMARK, k), direct)
            state = vector

    def test_first_update_at_every_parameter(self):
        for grid in (False, True):
            for key, params in audit.design(grid):
                self.assertEqual(
                    model.partial_map(ZERO, *params),
                    model.partial_closed(*params, 1),
                    key,
                )

    def test_all_horizons_at_benchmark(self):
        state = ZERO
        star = model.partial_root(*BENCHMARK)
        errors = [[], []]
        for k in range(1, 1001):
            status, state = model.partial_map(state, *BENCHMARK)
            self.assertEqual((status, state), model.partial_closed(*BENCHMARK, k))
            errors[0].append(model.rel_coeff(state, star))
            errors[1].append(model.rel_price(state, star))
        for series, expected in zip(errors, ([2, 4, 7, 11, 15], [1, 2, 5, 9, 14])):
            raw = [
                1 + max((k for k, e in enumerate(series, 1) if e > band), default=0)
                for band in model.BANDS
            ]
            self.assertEqual(raw, expected)
        for band, coeff, price in zip(
            model.BANDS, (2, 5, 10, 20, 20), (1, 2, 5, 10, 20), strict=True
        ):
            self.assertEqual(model.persistent_partial_exact(*BENCHMARK, band), coeff)
            self.assertEqual(
                model.persistent_partial_price_exact(*BENCHMARK, band), price
            )

    def test_chart_matches_the_direct_map(self):
        from plot_cycle import render

        chart = Path(__file__).resolve().parents[1] / "docs/finite-window.svg"
        self.assertEqual(render().encode(), chart.read_bytes())

    def test_pole_just_outside_the_window(self):
        # With epsilon = 2 and delta = 2**(-k), the first pole is at k.
        # The finite answer is undefined at 999. A pole at 1001 leaves
        # the whole measured path intact.
        for k in (999, 1001):
            params = F(8 * (2**(k + 1) - 1), 6), F(1), F(1, 128), F(1, 4)
            self.assertEqual(model.partial_parameters(*params)[3], k)
            for fn in (model.persistent_partial_exact, model.persistent_partial_price_exact):
                if k == 999:
                    with self.assertRaises(ValueError):
                        fn(*params, F(1, 20))
                else:
                    self.assertEqual(fn(*params, F(1, 20)), "NOT_ATTAINED_BY_1000")

    def test_two_cycle_stays_in_band(self):
        params = F(1), F(1, 100), F(25, 8), F(1, 4)
        star = model.partial_root(*params)
        state = ZERO
        states = []
        for _ in range(3):
            status, state = model.partial_map(state, *params)
            self.assertEqual(status, "DEFINED")
            states.append(state)
        self.assertNotEqual(states[0], states[1])
        self.assertEqual(states[0], states[2])
        for metric, entry, expected in (
            (model.rel_coeff, model.persistent_partial_exact, [F(26, 625), F(1, 25)]),
            (model.rel_price, model.persistent_partial_price_exact, [F(5, 148), F(125, 3848)]),
        ):
            self.assertEqual([metric(x, star) for x in states[:2]], expected)
            self.assertEqual(entry(*params, F(1, 20)), 1)
            self.assertEqual(entry(*params, expected[0]), 1)
            self.assertEqual(entry(*params, expected[1]), 1000)
            self.assertEqual(entry(*params, F(1, 100)), "NOT_ATTAINED_BY_1000")

    def test_finite_bands_across_stability_boundary(self):
        a, b, h = F(1), F(1, 100), F(1, 4)
        for shift in (-1, 0, 1, 10):
            eps = 1 + F(shift, 10000)
            c = (h * (1 - h) / eps - h**2) / (4 * b)
            params = a, b, c, h
            checked = audit.scan(*params)
            expected = 1 if shift <= 1 else "NOT_ATTAINED_BY_1000"
            self.assertEqual(checked["persistent_entry"]["0.05"], expected)
            for entry in (model.persistent_partial_exact, model.persistent_partial_price_exact):
                self.assertEqual(entry(*params, F(1, 20)), expected)
                self.assertEqual(entry(*params, F(1, 100)), "NOT_ATTAINED_BY_1000")
            if shift == 1:
                # At 4.5% the last even coefficient error passes and
                # the preceding odd one fails. The only suffix is K=1000.
                band = F(9, 200)
                self.assertGreater(model.partial_error_exact(*params, 999), band)
                self.assertLess(model.partial_error_exact(*params, 1000), band)
                self.assertEqual(model.persistent_partial_exact(*params, band), 1000)

    def test_negative_tolerance_is_invalid(self):
        for fn in (model.persistent_partial_exact, model.persistent_partial_price_exact):
            with self.assertRaises(ValueError):
                fn(*BENCHMARK, F(-1, 100))

    def test_unlisted_update_can_break_a_suffix(self):
        # Deliberately wide bands expose the last violation at K=7,
        # between the listed horizons 5 and 10. Neither metric has a pole.
        params = F(1), F(1), F(1, 128), F(1, 4)
        for error, entry, band in (
            (model.partial_error_exact, model.persistent_partial_exact, F(251, 200)),
            (model.partial_price_error_exact, model.persistent_partial_price_exact, F(301, 100)),
        ):
            self.assertGreater(error(*params, 7), band)
            self.assertLess(error(*params, 9), band)
            self.assertEqual(entry(*params, band), 10)

    def test_poles_terminate_the_path(self):
        # epsilon=2. These choices force delta = 2^(-K) for K=1,3,5.
        for k, a in ((1, 4), (3, 20), (5, 84)):
            params = F(a), F(1), F(1, 128), F(1, 4)
            self.assertEqual(model.finite_closed_orbit_pole(*params), (k, k))
            self.assertEqual(audit.scan(*params), {"pole_k": k})
            state = ZERO
            for i in range(1, k + 1):
                status, state = model.partial_map(state, *params)
                self.assertEqual((status, state), model.partial_closed(*params, i))
            self.assertEqual((status, state), ("EXACT_POLE", None))
            self.assertEqual(model.partial_closed(*params, k + 1), ("AFTER_POLE", None))
            with self.assertRaises(ValueError):
                model.partial_error_exact(*params, 1000)
            for entry in (model.persistent_partial_exact, model.persistent_partial_price_exact):
                with self.assertRaisesRegex(ValueError, "AFTER_POLE"):
                    entry(*params, F(1, 20))

    def test_near_critical_and_zero_slope_cases(self):
        a, b, h = F(4, 25), F(1), F(1, 4)
        for delta in (-F(1, 10**8), F(0), F(1, 10**8)):
            c = (h * (1 - h) / (1 + delta) - h**2) / (4 * b)
            params = a, b, c, h
            state = ZERO
            for k in range(1, 13):
                status, state = model.partial_map(state, *params)
                self.assertEqual((status, state), model.partial_closed(*params, k))
            if delta == 0:
                self.assertNotEqual(
                    model.partial_closed(*params, 1), model.partial_closed(*params, 2)
                )
                self.assertEqual(
                    model.partial_closed(*params, 1), model.partial_closed(*params, 3)
                )
        params = a, b, F(1, 128), F(1)
        self.assertEqual(
            model.partial_closed(*params, 1), ("DEFINED", model.partial_root(*params))
        )
        self.assertEqual(model.partial_error_exact(*params, 1000), 0)


if __name__ == "__main__":
    main()
