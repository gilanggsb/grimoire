import unittest

from policy import can_renew, loan_window


class PolicyTests(unittest.TestCase):
    def test_known_windows(self):
        self.assertEqual(loan_window("adult"), 14)
        self.assertEqual(loan_window("student"), 21)

    def test_unknown_member_type_is_rejected(self):
        with self.assertRaises(ValueError):
            loan_window("visitor")

    def test_renewal_policy_allows_first_renewal(self):
        loan = {"returned": None}
        self.assertTrue(can_renew(loan, 0))


if __name__ == "__main__":
    unittest.main()
