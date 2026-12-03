"""Offline regression for concurrent content-addressed GitHub Release uploads."""
import unittest
from unittest.mock import Mock, call, patch

import workspace_assets as assets


class ReleaseVisibilityTests(unittest.TestCase):
    def setUp(self):
        self.release = assets.Releases("fixture/repo")
        self.record = {"name": "bundle", "tag": "snapshot", "size": 123, "sha256": "a" * 64}
        self.final = {"name": "bundle", "state": "uploaded", "size": 123, "digest": "sha256:" + "a" * 64}
        self.open = dict(self.final, state="starter", size=0, digest=None)
        self.sleep = self.enterContext(patch.object(assets, "sleep"))
        self.enterContext(patch.object(assets, "ASSET_POLL_DELAYS", (1, 2)))

    def responses(self, *entries):
        # Exercise the real release cache and pagination. Each refreshed assets()
        # call must read the release and asset list again.
        replies = []
        for entry in entries:
            replies.extend([{"id": 17}, [entry] if entry is not None else []])
        self.release.api = Mock(side_effect=replies)

    def test_cached_pending_refreshed_until_digest_and_size_present(self):
        self.release.pages["snapshot"] = {"bundle": self.open}
        self.responses(dict(self.final, size=10, digest=None), self.final)
        self.assertTrue(self.release.present(self.record))
        self.assertEqual(self.sleep.call_args_list, [call(1), call(2)])
        self.assertEqual(self.release.api.call_count, 4)

    def test_pending_timeout_is_retryable_even_if_listing_flaps(self):
        self.responses(self.open, None, self.open)
        with self.assertRaisesRegex(assets.AssetPending, "Timed out.*Retry this command"):
            self.release.present(self.record)
        self.assertEqual(self.release.api.call_count, 6)
        self.assertEqual(self.sleep.call_args_list, [call(1), call(2)])

    def test_final_digest_or_size_mismatch_fails_without_sleep(self):
        for final in (dict(self.final, digest="sha256:" + "b" * 64), dict(self.final, size=124)):
            with self.subTest(final=final):
                self.responses(final)
                with self.assertRaisesRegex(assets.AssetError, "Final remote asset digest or size differs") as err:
                    self.release.present(self.record, refresh=True)
                self.assertNotIsInstance(err.exception, assets.AssetPending)
                self.assertEqual(self.release.api.call_count, 2)
                self.sleep.assert_not_called()

    def test_missing_before_upload_returns_false_but_after_upload_waits(self):
        self.responses(None)
        self.assertFalse(self.release.present(self.record))
        self.responses(None, self.final)
        self.assertTrue(self.release.present(self.record, refresh=True, await_visibility=True))
        self.sleep.assert_called_once_with(1)


if __name__ == "__main__":
    unittest.main()
