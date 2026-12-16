from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from skport_signin.config import (
    parse_runtime_settings,
    parse_sites,
    resolve_path,
)
from skport_signin.default_settings import (
    DEFAULT_SIGNIN_URL,
    build_default_settings,
    known_site_keys,
)
from skport_signin.errors import ConfigError
from skport_signin.file_io import write_text_atomic
from skport_signin.runtime import RuntimeContext, build_runtime_context


def register_parser(subparsers) -> None:
    parser = subparsers.add_parser(
        "configure-sites",
        help="Rewrite the configured sites in settings.json.",
    )
    parser.add_argument(
        "--enable-site",
        action="append",
        default=[],
        metavar="SITE",
        help="Enable a known site key. Repeat for multiple sites.",
    )
    parser.add_argument(
        "--disable-site",
        action="append",
        default=[],
        metavar="SITE",
        help="Disable a known site key. Repeat for multiple sites.",
    )
    parser.add_argument(
        "--share-arknights-profile",
        action="store_true",
        help="Share the Endfield browser profile with Arknights.",
    )
    parser.set_defaults(handler=handle_command)


def handle_command(args, runtime: RuntimeContext) -> int:
    configure_sites(
        runtime.app_paths.config_file,
        runtime=runtime,
        enabled_sites=resolve_enabled_sites(
            runtime.app_paths.config_file,
            enable_sites=args.enable_site,
            disable_sites=args.disable_site,
        ),
        share_profile_with_arknights=args.share_arknights_profile or None,
    )
    runtime.stdout.write(f"Configured sites in {runtime.app_paths.config_file}\n")
    return 0


def configure_sites(
    config_path: Path,
    *,
    runtime: RuntimeContext | None = None,
    enabled_sites: set[str] | None,
    share_profile_with_arknights: bool | None,
) -> None:
    runtime = runtime or build_runtime_context(config_override=str(config_path))
    data = _load_existing_config(config_path)
    defaults = build_default_settings(
        runtime.app_paths,
        enabled_sites=enabled_sites,
    )
    entries = {entry["key"]: entry for entry in defaults["sites"]}
    endfield, arknights = entries["endfield"], entries["arknights"]
    separate_profile = arknights["browser_profile_dir"]
    extra = []
    if config_path.exists() and data.get("sites") != []:
        existing = parse_sites(data, DEFAULT_SIGNIN_URL)
        if data.get("sites") is None:
            data.pop("sites", None)
            for field in ("signin_url", "attendance_path", "state_path", "browser_profile_dir"):
                data.pop(field, None)
        for site, raw in zip(existing, data.get("sites", [{}]), strict=True):
            if site.key in entries:
                entry = entries[site.key]
                entry.update({**raw, **asdict(site), "enabled": entry["enabled"]})
            else:
                extra.append(raw)

    if share_profile_with_arknights and arknights["enabled"]:
        arknights["browser_profile_dir"] = endfield["browser_profile_dir"]
    elif share_profile_with_arknights is False and profiles_shared(config_path):
        arknights["browser_profile_dir"] = separate_profile

    data = {**defaults, **data, "sites": [*entries.values(), *extra]}
    parse_runtime_settings(data, config_path, DEFAULT_SIGNIN_URL)

    config_path.parent.mkdir(parents=True, exist_ok=True)
    write_text_atomic(
        config_path,
        json.dumps(data, ensure_ascii=True, indent=2) + "\n",
        encoding="utf-8",
    )


def _load_existing_config(config_path: Path) -> dict:
    if not config_path.exists():
        return {}

    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Could not parse config file at {config_path}: {exc.msg}.") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"Configuration file at {config_path} must contain a JSON object.")
    return data


def profiles_shared(config_path: Path) -> bool:
    data = _load_existing_config(config_path)
    if not data.get("sites"):
        return False
    profiles = {
        site.key: resolve_path(config_path, site.browser_profile_dir)
        for site in parse_sites(data, DEFAULT_SIGNIN_URL)
    }
    return "endfield" in profiles and profiles["endfield"] == profiles.get("arknights")


def resolve_enabled_sites(
    config_path: Path,
    *,
    enable_sites: list[str],
    disable_sites: list[str],
    use_defaults: bool = False,
) -> set[str]:
    known = set(known_site_keys())
    requested_enable = {site.strip().casefold() for site in enable_sites if site.strip()}
    requested_disable = {site.strip().casefold() for site in disable_sites if site.strip()}
    unknown = (requested_enable | requested_disable) - known
    if unknown:
        known_sites_text = ", ".join(sorted(known))
        unknown_sites_text = ", ".join(sorted(unknown))
        raise ConfigError(
            f"Unknown site key(s): {unknown_sites_text}. Known sites: {known_sites_text}."
        )

    if requested_enable & requested_disable:
        overlap = ", ".join(sorted(requested_enable & requested_disable))
        raise ConfigError(f"Site key(s) cannot be both enabled and disabled: {overlap}.")

    enabled_sites = {"endfield"} if use_defaults else existing_enabled_sites(config_path)
    enabled_sites.update(requested_enable)
    enabled_sites.difference_update(requested_disable)
    if not enabled_sites:
        raise ConfigError("At least one site must be enabled.")
    return enabled_sites


def existing_enabled_sites(config_path: Path) -> set[str]:
    data = _load_existing_config(config_path)
    if not data.get("sites"):
        return {"endfield"}
    return {site.key for site in parse_sites(data, DEFAULT_SIGNIN_URL) if site.enabled}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Configure Skport_Signin sites for guided setup.")
    parser.add_argument("--config", default="config/settings.json", help="Path to settings.json")
    parser.add_argument(
        "--enable-site",
        action="append",
        default=[],
        help="Enable a known site key.",
    )
    parser.add_argument(
        "--disable-site",
        action="append",
        default=[],
        help="Disable a known site key.",
    )
    parser.add_argument(
        "--include-arknights",
        action="store_true",
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--share-arknights-profile",
        action="store_true",
        help="Use the same browser profile directory for Endfield and Arknights.",
    )
    return parser.parse_args(argv)


def legacy_main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    runtime = build_runtime_context(config_override=args.config)
    try:
        enable_sites = list(args.enable_site)
        if args.include_arknights and "arknights" not in [site.casefold() for site in enable_sites]:
            enable_sites.append("arknights")
        configure_sites(
            runtime.app_paths.config_file,
            runtime=runtime,
            enabled_sites=resolve_enabled_sites(
                runtime.app_paths.config_file,
                enable_sites=enable_sites,
                disable_sites=args.disable_site,
            ),
            share_profile_with_arknights=args.share_arknights_profile or None,
        )
    except FileNotFoundError as exc:
        print(f"Missing file: {exc}", file=sys.stderr)
        return 30
    except (ConfigError, ValueError) as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 30

    print("Configured Skport_Signin sites.")
    return 0


main = legacy_main
