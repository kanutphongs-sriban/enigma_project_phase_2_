import unittest
from bombe_starter_simplified import (
    BombeSimulator,
    CandidateChecker,
    CribMenu,
    crib_alignments,
)
from enigma import make_machine


class TestBombeStudent(unittest.TestCase):
    def test_01_invalid_and_oversized_crib(self):
        # Empty / non-letter crib raises ValueError
        with self.assertRaises(ValueError):
            crib_alignments('QAXD', '123 !@#')
        with self.assertRaises(ValueError):
            BombeSimulator('QAXD', '')

        # Crib longer than ciphertext has no valid alignments
        self.assertEqual(crib_alignments('ABC', 'ABCDEF'), [])

        # Colliding alignment offset raises ValueError in CribMenu
        with self.assertRaises(ValueError):
            CribMenu('QAXD', 'AB', 1)

    def test_02_propagation_contradiction_and_max_pairs(self):
        # Construct a menu with a loop that forces a contradiction under wrong guess
        ct = make_machine(positions='AAA', pairs=('AB', 'CD')).process_text('AAAA')
        attack = BombeSimulator(ct, 'AAAA')
        menu = attack.menu(0)

        # True hypothesis S(A)='B' succeeds
        valid = attack.propagate(menu, ('I', 'II', 'III'), 'AAA', 'A', 'B')
        self.assertIn('AB', valid['pairs'])

        # False hypothesis S(A)='Z' triggers a contradictory plugboard deduction
        with self.assertRaises(ValueError):
            attack.propagate(menu, ('I', 'II', 'III'), 'AAA', 'A', 'Z')

        # Enforcing max_pairs=0 rejects any nontrivial swap
        with self.assertRaises(ValueError):
            attack.propagate(menu, ('I', 'II', 'III'), 'AAA', 'A', 'B', max_pairs=0)

    def test_03_short_crib_produces_nonunique_false_positives(self):
        # A 1-letter crib matches ~1/26 of all 17,576 window settings (~676 false positives)
        ciphertext = make_machine(positions='KLM').process_text('SECRETMESSAGE')
        attack = BombeSimulator(ciphertext, 'S')
        matches = attack.search_no_plugboard(orders=[('I', 'II', 'III')], offsets=[0])
        self.assertGreater(len(matches), 500)
        self.assertIn((('I', 'II', 'III'), 'KLM', 0), matches)

    def test_04_intercept_a_and_b_workflow(self):
        # Verify Intercept A alignments and recovery
        ct_a = 'CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'
        crib = 'WETTERVORHERSAGE'
        attack_a = BombeSimulator(ct_a, crib)
        self.assertEqual(attack_a.alignments(), [0, 2, 3, 4, 7, 8, 11, 13])
        matches_a = attack_a.search_no_plugboard(orders=[('I', 'II', 'III')])
        self.assertEqual(len(matches_a), 1)
        order, win, offset = matches_a[0]
        check_a = CandidateChecker(ct_a, crib, offset).check(order, win, ())
        self.assertTrue(check_a['matches_crib'])
        self.assertTrue(check_a['plaintext'].startswith(crib))

        # Verify Intercept B menu degree & guided run_menu
        ct_b = 'PBFOFEPATRCLANWUMDYLLECSCMBTU'
        attack_b = BombeSimulator(ct_b, crib)
        menu_b = attack_b.menu(0)
        self.assertEqual(menu_b.suggested_test_letter(), 'E')
        stops_b = attack_b.run_menu(menu_b, ('I', 'II', 'III'), ['AAA', 'PRA', 'ZZZ'])
        self.assertGreaterEqual(len(stops_b), 1)


if __name__ == '__main__':
    unittest.main()