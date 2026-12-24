#!/usr/bin/env python3
"""Call the official installed ToDesk CLI and display query results.

This example only spawns the local official ``todesk-cli`` executable.
It does not implement or call any third-party ToDesk protocol or SDK.
"""

import argparse
import json
import subprocess
import sys


def run_cli(executable, command):
    """Run a JSON-capable CLI command and preserve the actual exit code."""
    try:
        process = subprocess.run(
            [executable, *command, "--json"],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as error:
        print(f"Cannot start ToDesk CLI: {error}", file=sys.stderr)
        return 1, None

    try:
        result = json.loads(process.stdout)
    except json.JSONDecodeError:
        print(process.stderr.strip() or "ToDesk CLI did not return valid JSON.", file=sys.stderr)
        return process.returncode or 1, None

    if not isinstance(result, dict):
        print("Unexpected ToDesk CLI JSON result.", file=sys.stderr)
        return process.returncode or 1, None

    if process.returncode != 0 or result.get("success") is not True:
        data = result.get("data")
        message = data.get("msg") if isinstance(data, dict) else None
        reason = data.get("reason") if isinstance(data, dict) else None
        error_message = message or process.stderr.strip() or json.dumps(result, ensure_ascii=False)
        details = f"exit_code={process.returncode}"
        if isinstance(reason, str) and reason:
            details += f", reason={reason}"
        print(f"{error_message} ({details})", file=sys.stderr)
        return process.returncode or 1, None

    return 0, result.get("data")


def main():
    commands = {
        "online": ["device", "list"],
        "devices": ["device", "list"],
        "connections": ["device", "status"],
        "device-id": ["device", "id"],
        "local-sessions": ["lterm", "list"],
    }

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", default="todesk-cli", help="Path to the installed ToDesk CLI")
    parser.add_argument("operation", choices=commands.keys(), help="Query to perform")
    args = parser.parse_args()

    exit_code, data = run_cli(args.cli, commands[args.operation])
    if exit_code != 0:
        return exit_code

    if args.operation == "online":
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            print("Unexpected device list response.", file=sys.stderr)
            return 1
        if any(not isinstance(item, dict) for item in data["items"]):
            print("Unexpected device item in response.", file=sys.stderr)
            return 1
        devices = [item for item in data["items"] if item.get("is_online") is True]
        data = {"items": devices}

    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
