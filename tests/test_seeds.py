import argparse
import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoinstall"))
from generate_seeds import hostname, render_seed

# Synthetic format fixture; not a real account credential.
FAKE_HASH = "$6$fixture$" + "A" * 86


class SeedTests(unittest.TestCase):
    def test_seed_configuration(self):
        userdata, metadata = render_seed("web01", FAKE_HASH)
        self.assertTrue(userdata.startswith("#cloud-config\n"))
        config = yaml.safe_load(userdata)["autoinstall"]
        self.assertEqual(config["identity"]["hostname"], "web01")
        self.assertEqual(config["identity"]["username"], "student")
        self.assertTrue(config["ssh"]["install-server"])
        self.assertTrue(config["network"]["ethernets"]["dhcp-interface"]["dhcp4"])
        self.assertEqual(yaml.safe_load(metadata)["instance-id"], "web01-autoinstall")

    def test_distinct_hosts(self):
        _, first = render_seed("web01", FAKE_HASH)
        _, second = render_seed("dns01", FAKE_HASH)
        self.assertNotEqual(first, second)

    def test_bad_hostname(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            hostname("../unsafe")

    def test_bad_password_hash(self):
        with self.assertRaises(ValueError):
            render_seed("web01", "placeholder")


if __name__ == "__main__":
    unittest.main()
