import copy
import json
import unittest
from pathlib import Path

from scripts.validate_registry import RegistryValidationError, validate_registry


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "adapter-registry.json"


class RegistryValidationTests(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_current_registry_is_valid(self):
        validate_registry(self.registry)

    def test_rejects_wrong_schema_or_node_identity(self):
        invalid_schema = copy.deepcopy(self.registry)
        invalid_schema["schemaVersion"] = "2.0.0"
        with self.assertRaisesRegex(RegistryValidationError, "schemaVersion"):
            validate_registry(invalid_schema)

        invalid_node = copy.deepcopy(self.registry)
        invalid_node["node"]["id"] = "UNTRUSTED-NODE"
        with self.assertRaisesRegex(RegistryValidationError, "node.id"):
            validate_registry(invalid_node)

    def test_rejects_duplicate_and_unknown_adapter_ids(self):
        duplicate = copy.deepcopy(self.registry)
        duplicate["adapters"].append(copy.deepcopy(duplicate["adapters"][0]))
        with self.assertRaisesRegex(RegistryValidationError, "duplicate adapter ID"):
            validate_registry(duplicate)

        unknown = copy.deepcopy(self.registry)
        unknown["adapters"][0]["id"] = "arbitrary-command-runner"
        with self.assertRaisesRegex(RegistryValidationError, "unknown adapter ID"):
            validate_registry(unknown)

    def test_rejects_unknown_fields_that_could_carry_secrets(self):
        invalid = copy.deepcopy(self.registry)
        invalid["adapters"][0]["accessToken"] = "ghp_example_not_real"
        with self.assertRaisesRegex(RegistryValidationError, "unknown field"):
            validate_registry(invalid)

    def test_rejects_secret_like_values_in_public_text(self):
        invalid = copy.deepcopy(self.registry)
        invalid["adapters"][0]["description"] = "Authorization: Bearer abcdefghijklmnopqrstuvwxyz"
        with self.assertRaisesRegex(RegistryValidationError, "secret-like"):
            validate_registry(invalid)

    def test_rejects_non_https_or_unapproved_links(self):
        invalid_scheme = copy.deepcopy(self.registry)
        invalid_scheme["adapters"][1]["pagesUrl"] = "javascript:alert(1)"
        with self.assertRaisesRegex(RegistryValidationError, "HTTPS"):
            validate_registry(invalid_scheme)

        invalid_host = copy.deepcopy(self.registry)
        invalid_host["adapters"][1]["pagesUrl"] = "https://evil.example/tool"
        with self.assertRaisesRegex(RegistryValidationError, "host"):
            validate_registry(invalid_host)


    def test_rejects_root_pages_url_and_malformed_port(self):
        root_pages = copy.deepcopy(self.registry)
        root_pages["adapters"][1]["pagesUrl"] = "https://spineanimator.github.io/"
        with self.assertRaisesRegex(RegistryValidationError, "Pages path"):
            validate_registry(root_pages)

        malformed_port = copy.deepcopy(self.registry)
        malformed_port["adapters"][1]["pagesUrl"] = "https://spineanimator.github.io:invalid/scripts-psd-2-spine/"
        with self.assertRaisesRegex(RegistryValidationError, "port"):
            validate_registry(malformed_port)


    def test_rejects_external_source_repositories_and_non_wiki_documentation(self):
        external_source = copy.deepcopy(self.registry)
        external_source["adapters"][0]["sourceRepository"] = "https://github.com/attacker/project"
        with self.assertRaisesRegex(RegistryValidationError, "SpineAnimator repository"):
            validate_registry(external_source)

        external_docs = copy.deepcopy(self.registry)
        external_docs["adapters"][0]["documentationUrl"] = "https://github.com/SpineAnimator/scripts-psd-2-spine"
        with self.assertRaisesRegex(RegistryValidationError, "SA-WIKI"):
            validate_registry(external_docs)

    def test_rejects_invalid_calendar_dates_and_oversized_lists(self):
        invalid_date = copy.deepcopy(self.registry)
        invalid_date["updatedAt"] = "2026-02-31"
        with self.assertRaisesRegex(RegistryValidationError, "updatedAt"):
            validate_registry(invalid_date)

        oversized = copy.deepcopy(self.registry)
        oversized["adapters"] = oversized["adapters"] * 9
        with self.assertRaisesRegex(RegistryValidationError, "maximum"):
            validate_registry(oversized)


if __name__ == "__main__":
    unittest.main()
