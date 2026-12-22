"""Validate the public SpineAnimator adapter registry using only Python's stdlib."""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "adapter-registry.json"
REGISTRY_SCHEMA_VERSION = "1.0.0"
NODE_ID = "SA-INFRA-TOOLS-ADAPTER"
NODE_REPOSITORY = "https://github.com/SpineAnimator/tools-adapter"
NODE_PAGES = "https://spineanimator.github.io/tools-adapter/"
NODE_WIKI = "https://github.com/SpineAnimator/SA-wiki"

ALLOWED_ADAPTER_IDS = {
    "sa-marge-native",
    "psd-to-spine-browser",
    "spine-cli-local",
    "provider-adapters",
}
ROOT_FIELDS = {"schemaVersion", "updatedAt", "node", "notice", "adapters"}
NODE_FIELDS = {"id", "name", "role", "repository", "pages", "wiki"}
ADAPTER_FIELDS = {
    "id", "name", "description", "status", "integration",
    "sourceRepository", "pagesUrl", "documentationUrl",
}
ADAPTER_REQUIRED_FIELDS = ADAPTER_FIELDS - {"pagesUrl"}
SECRET_PATTERNS = (
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/-]{16,}", re.IGNORECASE),
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
)


class RegistryValidationError(ValueError):
    """Raised when public adapter registry data violates its contract."""


def _require_object(value: object, field: str) -> dict:
    if not isinstance(value, dict):
        raise RegistryValidationError(f"{field} must be an object")
    return value


def _require_fields(value: dict, required: set[str], allowed: set[str], field: str) -> None:
    missing = required - value.keys()
    unknown = value.keys() - allowed
    if missing:
        raise RegistryValidationError(f"{field} missing required field(s): {', '.join(sorted(missing))}")
    if unknown:
        raise RegistryValidationError(f"{field} contains unknown field(s): {', '.join(sorted(unknown))}")


def _text(value: object, field: str, maximum: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RegistryValidationError(f"{field} must be a non-empty string")
    if len(value) > maximum:
        raise RegistryValidationError(f"{field} exceeds {maximum} characters")
    if any(ord(char) < 32 for char in value):
        raise RegistryValidationError(f"{field} contains control characters")
    for pattern in SECRET_PATTERNS:
        if pattern.search(value):
            raise RegistryValidationError(f"{field} contains a secret-like value")
    return value.strip()


def _https_url(value: object, field: str, allowed_hosts: set[str]) -> str:
    url = _text(value, field, 512)
    parsed = urlsplit(url)
    if parsed.scheme.lower() != "https":
        raise RegistryValidationError(f"{field} must use HTTPS")
    if (parsed.hostname or "").lower() not in allowed_hosts:
        raise RegistryValidationError(f"{field} uses an unapproved host")
    try:
        port = parsed.port
    except ValueError as error:
        raise RegistryValidationError(f"{field} contains a malformed port") from error
    if parsed.username or parsed.password or port is not None:
        raise RegistryValidationError(f"{field} must not contain credentials or a custom port")
    if parsed.query or parsed.fragment or not parsed.path.startswith("/"):
        raise RegistryValidationError(f"{field} must not contain a query or fragment")
    if "\\" in url:
        raise RegistryValidationError(f"{field} contains an invalid URL separator")
    return url


def validate_registry(value: object) -> None:
    root = _require_object(value, "registry")
    _require_fields(root, ROOT_FIELDS, ROOT_FIELDS, "registry")

    if root["schemaVersion"] != REGISTRY_SCHEMA_VERSION:
        raise RegistryValidationError(f"schemaVersion must be {REGISTRY_SCHEMA_VERSION}")

    updated_at = _text(root["updatedAt"], "updatedAt", 10)
    try:
        parsed_date = dt.date.fromisoformat(updated_at)
    except ValueError as error:
        raise RegistryValidationError("updatedAt must be a real calendar date in YYYY-MM-DD format") from error
    if parsed_date.isoformat() != updated_at:
        raise RegistryValidationError("updatedAt must use YYYY-MM-DD format")

    node = _require_object(root["node"], "node")
    _require_fields(node, NODE_FIELDS, NODE_FIELDS, "node")
    if node["id"] != NODE_ID:
        raise RegistryValidationError(f"node.id must be {NODE_ID}")
    if node["role"] != "public-static-adapter-catalogue":
        raise RegistryValidationError("node.role must identify a public static catalogue")
    _text(node["name"], "node.name", 100)
    if node["repository"] != NODE_REPOSITORY:
        raise RegistryValidationError("node.repository is not canonical")
    if node["pages"] != NODE_PAGES:
        raise RegistryValidationError("node.pages is not canonical")
    if node["wiki"] != NODE_WIKI:
        raise RegistryValidationError("node.wiki is not canonical")

    _text(root["notice"], "notice", 300)
    adapters = root["adapters"]
    if not isinstance(adapters, list) or not 1 <= len(adapters) <= 32:
        raise RegistryValidationError("adapters must be a list with a maximum of 32 entries")

    seen: set[str] = set()
    for index, raw_adapter in enumerate(adapters):
        field = f"adapters[{index}]"
        adapter = _require_object(raw_adapter, field)
        _require_fields(adapter, ADAPTER_REQUIRED_FIELDS, ADAPTER_FIELDS, field)

        adapter_id = _text(adapter["id"], f"{field}.id", 64)
        if adapter_id not in ALLOWED_ADAPTER_IDS:
            raise RegistryValidationError(f"{field} contains unknown adapter ID: {adapter_id}")
        if adapter_id in seen:
            raise RegistryValidationError(f"duplicate adapter ID: {adapter_id}")
        seen.add(adapter_id)

        _text(adapter["name"], f"{field}.name", 100)
        _text(adapter["description"], f"{field}.description", 500)
        _text(adapter["status"], f"{field}.status", 120)
        _text(adapter["integration"], f"{field}.integration", 180)
        source = _https_url(adapter["sourceRepository"], f"{field}.sourceRepository", {"github.com"})
        source_path = urlsplit(source).path.strip("/").split("/")
        if len(source_path) != 2 or source_path[0] != "SpineAnimator":
            raise RegistryValidationError(f"{field}.sourceRepository must point to a SpineAnimator repository")

        documentation = _https_url(
            adapter["documentationUrl"], f"{field}.documentationUrl", {"github.com"}
        )
        if not urlsplit(documentation).path.startswith("/SpineAnimator/SA-wiki"):
            raise RegistryValidationError(f"{field}.documentationUrl must point to SA-WIKI")

        if "pagesUrl" in adapter:
            page_url = _https_url(
                adapter["pagesUrl"], f"{field}.pagesUrl", {"spineanimator.github.io"}
            )
            path_segments = [segment for segment in urlsplit(page_url).path.strip("/").split("/") if segment]
            if not path_segments:
                raise RegistryValidationError(f"{field}.pagesUrl must point to a Pages path")


def main() -> int:
    try:
        raw = REGISTRY_PATH.read_text(encoding="utf-8")
        registry = json.loads(raw)
        validate_registry(registry)
    except (OSError, UnicodeError, json.JSONDecodeError, RegistryValidationError) as error:
        print(f"Registry validation failed: {error}", file=sys.stderr)
        return 1

    print(
        "Registry valid: schema "
        + REGISTRY_SCHEMA_VERSION
        + "; "
        + str(len(registry["adapters"]))
        + " adapter entries"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
