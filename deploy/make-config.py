#!/usr/bin/env python3
"""Derive this deployment's Wrangler config from upstream's wrangler.kv.toml.

Upstream's file stays the source of truth for Durable Objects, migrations and
crons, so new releases bring their own changes. Only account-specific and
hardening settings are applied here.

usage: make-config.py <upstream wrangler.kv.toml> <output.json> <main> <on|off> [--prebuilt]
"""
import json
import sys
import tomllib

# Resource IDs are identifiers, not credentials.
D1_IDS = {"DB": "4ce6b2d6-4c49-4c9c-a6d2-33b7e9367653"}
KV_IDS = {"ATTACHMENTS_KV": "531fac3c6f08419582a6b1bd61cb6b53"}


def pin(entries, ids, field, kind):
    for entry in entries:
        binding = entry["binding"]
        if binding not in ids:
            sys.exit(f"Upstream added a new {kind} binding '{binding}'. "
                     "Create the resource and add its ID to deploy/make-config.py.")
        entry[field] = ids[binding]


def main():
    source, output, entrypoint, web_vault = sys.argv[1:5]
    if web_vault not in ("on", "off"):
        sys.exit("web vault must be 'on' or 'off'")
    with open(source, "rb") as f:
        config = tomllib.load(f)

    # Never run upstream's build command where the Cloudflare token is present.
    config.pop("build", None)
    config["name"] = "nodewarden"
    config["main"] = entrypoint
    pin(config.get("d1_databases", []), D1_IDS, "database_id", "D1")
    pin(config.get("kv_namespaces", []), KV_IDS, "id", "KV")

    # The firewall rules protect vault.pencel.dev only, so allow no other hostname.
    config["workers_dev"] = False
    config["preview_urls"] = False

    if web_vault == "off":
        config.pop("assets", None)
    config.setdefault("vars", {})["HIDE_WEB_VAULT"] = "1" if web_vault == "off" else "0"

    if "--prebuilt" in sys.argv[5:]:
        config["no_bundle"] = True

    with open(output, "w") as f:
        json.dump(config, f, indent=2)


main()
