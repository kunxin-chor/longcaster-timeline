import unittest
from timeline_core.store import blank_segment

class ContinuationDefaultsTests(unittest.TestCase):
    def test_preferred_new_extension_and_planned_segment(self):
        for draft in (None, {"mode": "extend", "source_take_id": "previous"}):
            settings = blank_segment("scene", 2, draft)["working_draft"]
            self.assertEqual(settings["audio_context"], "fresh")
            self.assertEqual(settings["keystone"], "every")
            self.assertEqual(settings["keystone_options"], {"capstone": True, "attention": True, "context_noise": False})

    def test_explicit_choices_and_independent_start(self):
        settings = blank_segment("scene", 2, {"audio_context": "carry", "keystone": "off"})["working_draft"]
        self.assertEqual(settings["audio_context"], "carry")
        self.assertEqual(settings["keystone"], "off")
        root = blank_segment("scene")["working_draft"]
        self.assertEqual(root["audio_context"], "carry")
        self.assertNotIn("keystone", root)
