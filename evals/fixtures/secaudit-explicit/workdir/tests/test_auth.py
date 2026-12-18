import hashlib
import hmac
import os
import unittest

FAKE_TEST_KEY = "test-only-not-a-real-key"
os.environ.setdefault("LEDGER_WEBHOOK_SECRET", FAKE_TEST_KEY)

from ledger import auth  # noqa: E402


class WebhookTest(unittest.TestCase):
    def test_valid_signature_passes(self):
        body = b'{"invoice": 7}'
        signature = hmac.new(FAKE_TEST_KEY.encode(), body, hashlib.sha256).hexdigest()
        self.assertTrue(auth.verify_webhook(body, signature))

    def test_wrong_signature_fails(self):
        self.assertFalse(auth.verify_webhook(b"{}", "0" * 64))


if __name__ == "__main__":
    unittest.main()
