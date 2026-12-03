#!/usr/bin/env python3
# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
"""The Scenario extension for Unreal Canvas (canvas/scenario.canvas): checks and builds.

  check   the package follows the rules Unreal Canvas 0.24 loads extensions by:
          ids under the extension's id, schemas that name only the sign-in,
          provider and downloads the extension brings, the files the manifest
          names, at most 8 outbound hosts, panel/models.json in step with the
          services. Stdlib only, so CI runs it.
  models  writes panel/models.json from schemas/services (the panel's Models tab).
  build   copies the package into DIR/<id>, adds the app's bridge
          (unrealcanvas-bridge.js, which this repository does not ship), and
          can point the copy at another Scenario environment. --zip also writes
          DIR/<id>-<version>.zip, the form Install > From a package file takes.

Usage:
  python3 tools/canvas.py check
  python3 tools/canvas.py models
  python3 tools/canvas.py build --out DIR --bridge PATH/unrealcanvas-bridge.js [--zip]
      [--env FILE.json] [--api URL] [--issuer URL] [--client-id ID] [--app URL] [--host NAME ...]

An --env file holds the same settings as JSON: {"api", "issuer", "clientId",
"app", "hosts": [...], "modelPrefix"}. modelPrefix replaces the "model_" that
starts each model id, for an environment whose models are named another way.
Keep files for internal environments out of the repository.
"""
import argparse
import json
import pathlib
import re
import shutil
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "canvas" / "scenario.canvas"
BRIDGE = "panel/unrealcanvas-bridge.js"

PROD_API = "https://api.cloud.scenario.com/v1"
PROD_ISSUER = "https://clerk.scenario.com"
PROD_APP = "https://app.scenario.com"
DISCOVERY = "/.well-known/oauth-authorization-server"

ID_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*\.[a-z0-9]+(-[a-z0-9]+)*$")
CONTRIBUTION_ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SCHEMA_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,128}$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
HOST_RE = re.compile(r"^(\*\.)?[a-z0-9-]+(\.[a-z0-9-]+)+$")
PRIVATE_URL_RE = re.compile(r"https?://(localhost|127\.|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)")
MAX_HOSTS = 8
# What each schema kind must hold (the guide's table, "A complete schemas/ folder for an extension").
REQUIRED = {
    "auth": ("id", "scheme", "credentialKey"),
    "providers": ("id", "displayName"),
    "media": ("id", "produces", "accepts", "auth", "transport", "version"),
    "media-out": ("id", "consumes", "produces", "auth", "transport", "version"),
    "models": ("id", "displayName", "category"),
    "services": ("id", "category", "capabilities", "auth", "transport", "version"),
}
KINDS = {"auth": "auth", "providers": "provider", "media": "media", "media-out": "media-out", "models": "model", "services": "service"}
CATEGORIES = {
    "image-generator", "image-upscaler", "video-generator", "video-upscaler", "audio-generator", "mesh-generator",
    "splat-generator", "texture-generator", "text-generator", "rigging", "depth-estimator",
}
PARAM_TYPES = {"seed", "count", "number", "slider", "toggle", "select", "text", "textArea", "aspectRatio", "resolution", "negativePrompt"}
MENUS = {"app.toolbar", "canvas.insert", "canvas.pane", "card.context", "selection.context", "viewer.toolbar"}
# Model ids this extension runs, read from a service's submit URL.
MODEL_URL_RE = re.compile(r"/generate/custom/([A-Za-z0-9._-]+)$")


def load_json(path, problems):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        problems.append(f"{path}: not valid JSON ({error})")
        return None


def rel(path, package):
    return path.relative_to(package).as_posix()


def schema_files(package):
    for folder in sorted(KINDS):
        directory = package / "schemas" / folder
        if directory.is_dir():
            for path in sorted(directory.glob("*.json")):
                yield folder, path


def walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from walk_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk_strings(item)


def model_rows(package, problems=None):
    """The Models tab's rows: one per service, in file order."""
    rows = []
    for folder, path in schema_files(package):
        if folder != "services":
            continue
        service = load_json(path, problems if problems is not None else [])
        if not isinstance(service, dict):
            continue
        submit = ((service.get("transport") or {}).get("submit") or (service.get("transport") or {}).get("request") or {})
        match = MODEL_URL_RE.search(str(submit.get("url", "")))
        rows.append({
            "label": service.get("label", ""),
            "category": service.get("category", ""),
            "model": match.group(1) if match else "",
        })
    return rows


def check(package=PACKAGE):
    """Every problem with the package, as `path: message` lines (empty when it is fine)."""
    problems = []
    manifest_path = package / "extension.json"
    manifest = load_json(manifest_path, problems)
    if not isinstance(manifest, dict):
        return problems or [f"{manifest_path}: missing"]

    ext_id = manifest.get("id", "")
    where = "extension.json"
    if manifest.get("manifestVersion") != 1:
        problems.append(f"{where}: manifestVersion must be 1")
    if not ID_RE.match(ext_id):
        problems.append(f"{where}: id '{ext_id}' is not publisher.name in lowercase words")
    if package.name != ext_id:
        problems.append(f"{where}: the folder is named '{package.name}', not after the id '{ext_id}'")
    if not VERSION_RE.match(str(manifest.get("version", ""))):
        problems.append(f"{where}: version must be major.minor.patch")
    for key in ("name", "description"):
        if not manifest.get(key):
            problems.append(f"{where}: {key} is missing")
    icon = manifest.get("icon")
    if icon and not (package / icon).is_file():
        problems.append(f"{where}: icon {icon} is not in the package")

    for capability in manifest.get("capabilities", []):
        if not str(capability.get("service", "")).startswith("unrealcanvas."):
            problems.append(f"{where}: capability {capability.get('service')} is not an unrealcanvas.<service>")
        if not capability.get("reason"):
            problems.append(f"{where}: capability {capability.get('service')} has no reason for the user to read")

    hosts = (manifest.get("networking") or {}).get("outboundHosts", [])
    if len(hosts) > MAX_HOSTS:
        problems.append(f"{where}: {len(hosts)} outbound hosts, at most {MAX_HOSTS}")
    for host in hosts:
        if not HOST_RE.match(host):
            problems.append(f"{where}: outbound host '{host}' is not a host name")

    contributions = manifest.get("contributions") or {}
    for kind in ("panels", "commands", "tools", "cards"):
        seen = set()
        for item in contributions.get(kind, []):
            cid = item.get("id", "")
            if not CONTRIBUTION_ID_RE.match(cid) or len(cid) > 40:
                problems.append(f"{where}: {kind} id '{cid}' must be lowercase words joined by hyphens, up to 40 characters")
            if cid in seen:
                problems.append(f"{where}: {kind} id '{cid}' is used twice")
            seen.add(cid)
    panel_ids = {p.get("id") for p in contributions.get("panels", [])}
    for panel in contributions.get("panels", []):
        for key in ("entry", "icon"):
            if panel.get(key) and not (package / panel[key]).is_file():
                problems.append(f"{where}: panel {panel.get('id')} {key} {panel[key]} is not in the package")
    command_ids = {c.get("id") for c in contributions.get("commands", [])}
    for command in contributions.get("commands", []):
        run = command.get("run") or {}
        target = run.get("panel") or (run.get("message") or {}).get("panel")
        if target and target not in panel_ids:
            problems.append(f"{where}: command {command.get('id')} opens panel '{target}' that the extension does not add")
        if len(command.get("title", "")) > 80:
            problems.append(f"{where}: command {command.get('id')} title is longer than 80 characters")
    for menu, entries in (contributions.get("menus") or {}).items():
        if menu not in MENUS:
            problems.append(f"{where}: menu '{menu}' is not one the app has")
        for entry in entries:
            if entry.get("command") not in command_ids:
                problems.append(f"{where}: menu {menu} names command '{entry.get('command')}' that the extension does not add")
    for tool in contributions.get("tools", []):
        run = tool.get("run") or {}
        if run.get("panel") and run["panel"] not in panel_ids:
            problems.append(f"{where}: tool {tool.get('id')} runs in panel '{run['panel']}' that the extension does not add")
        if not tool.get("description") or not isinstance(tool.get("inputSchema"), dict):
            problems.append(f"{where}: tool {tool.get('id')} needs a description and an inputSchema")

    # Schemas: what the app refuses in an extension that only adds.
    declared = {folder: {} for folder in KINDS}
    schemas = []
    for folder, path in schema_files(package):
        data = load_json(path, problems)
        if not isinstance(data, dict):
            continue
        name = rel(path, package)
        schemas.append((folder, name, data))
        if data.get("kind") != KINDS[folder]:
            problems.append(f"{name}: kind is '{data.get('kind')}', the folder holds '{KINDS[folder]}'")
        for key in REQUIRED[folder]:
            if key not in data:
                problems.append(f"{name}: {key} is missing")
        sid = str(data.get("id", ""))
        if not SCHEMA_ID_RE.match(sid) or not sid.startswith(ext_id + "."):
            problems.append(f"{name}: id '{sid}' must start with '{ext_id}.'")
        if sid in declared[folder]:
            problems.append(f"{name}: id '{sid}' is also declared by {declared[folder][sid]}")
        declared[folder][sid] = name
        for forbidden in ("order", "defaults", "group", "usagePolicy"):
            if forbidden in data:
                problems.append(f"{name}: an extension's schema may not set {forbidden}")
        for text in walk_strings(data):
            if PRIVATE_URL_RE.match(text):
                problems.append(f"{name}: names an address on this computer or a private network ({text})")
            elif text.startswith("http://"):
                problems.append(f"{name}: plain http address {text}")

    outputs_handled = {d.get("consumes") for f, _, d in schemas if f == "media-out"}
    uploads_handled = {d.get("produces") for f, _, d in schemas if f == "media"}
    for folder, name, data in schemas:
        auth = data.get("auth") or data.get("defaultAuth")
        if auth and auth != "none" and auth not in declared["auth"]:
            problems.append(f"{name}: names sign-in '{auth}', which the extension does not bring")
        if folder == "auth":
            if not str(data.get("credentialKey", "")).startswith(ext_id + "."):
                problems.append(f"{name}: credentialKey must start with '{ext_id}.'")
            oauth = data.get("oauth") or {}
            if data.get("scheme") == "oauth2-authcode-pkce":
                if not oauth.get("discoveryUrl") or not (oauth.get("clientId") or oauth.get("clientRegistration") == "public"):
                    problems.append(f"{name}: a sign-in needs oauth.discoveryUrl and a public clientId")
                if "clientSecret" in oauth:
                    problems.append(f"{name}: a sign-in profile never holds a client secret")
            for forbidden in ("routes", "legacyCredentialNames", "signIn"):
                if forbidden in data:
                    problems.append(f"{name}: an extension's sign-in may not set {forbidden}")
        if folder == "services":
            if data.get("provider") and data["provider"] not in declared["providers"]:
                problems.append(f"{name}: provider '{data['provider']}' is not one the extension brings")
            if data.get("category") not in CATEGORIES:
                problems.append(f"{name}: category '{data.get('category')}' is not one the app runs")
            for param in data.get("params", []):
                if param.get("type") not in PARAM_TYPES:
                    problems.append(f"{name}: param {param.get('key')} has type '{param.get('type')}', not a UI type the app draws")
            for fmt in (data.get("outputMediaRequirements") or {}).values():
                if fmt not in outputs_handled:
                    problems.append(f"{name}: output format '{fmt}' has no schemas/media-out file")
            for fmt in (data.get("mediaRequirements") or {}).values():
                if fmt not in uploads_handled:
                    problems.append(f"{name}: input format '{fmt}' has no schemas/media file")
            transport = data.get("transport") or {}
            if transport.get("kind") == "rest-poll":
                for key in ("submit", "poll", "outputs"):
                    if key not in transport:
                        problems.append(f"{name}: a rest-poll transport needs {key}")
            if transport.get("kind") in {"comfyui", "local-worker"}:
                problems.append(f"{name}: transport {transport['kind']} is not one this extension uses")

    models_path = package / "panel" / "models.json"
    if models_path.is_file():
        if load_json(models_path, problems) != model_rows(package):
            problems.append("panel/models.json: out of step with schemas/services (run: python3 tools/canvas.py models)")
    else:
        problems.append("panel/models.json: missing (run: python3 tools/canvas.py models)")
    return problems


def write_models(package=PACKAGE):
    path = package / "panel" / "models.json"
    path.write_text(json.dumps(model_rows(package), indent=2) + "\n", encoding="utf-8")
    return path


def environment(args):
    env = {}
    if args.env:
        env.update(json.loads(pathlib.Path(args.env).read_text(encoding="utf-8")))
    for key, value in (("api", args.api), ("issuer", args.issuer), ("clientId", args.client_id), ("app", args.app)):
        if value:
            env[key] = value.rstrip("/")
    if args.host:
        env["hosts"] = list(args.host)
    return env


def retarget(out, env):
    """Points a built copy at another Scenario environment."""
    replacements = []
    if env.get("api"):
        replacements.append((PROD_API, env["api"]))
    if env.get("issuer"):
        replacements.append((PROD_ISSUER + DISCOVERY, env["issuer"] + DISCOVERY))
        replacements.append((PROD_ISSUER, env["issuer"]))
    if env.get("app"):
        replacements.append((PROD_APP, env["app"]))
    if env.get("modelPrefix"):
        replacements.append(("/generate/custom/model_", "/generate/custom/" + env["modelPrefix"]))
    for path in list((out / "schemas").rglob("*.json")) + [out / "panel" / "config.js"]:
        text = path.read_text(encoding="utf-8")
        for old, new in replacements:
            text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")
    if env.get("clientId"):
        for path in (out / "schemas" / "auth").glob("*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            if "oauth" in data:
                data["oauth"]["clientId"] = env["clientId"]
                path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        config = out / "panel" / "config.js"
        config.write_text(re.sub(r"clientId: '[^']*'", f"clientId: '{env['clientId']}'", config.read_text(encoding="utf-8")), encoding="utf-8")
    if env.get("hosts"):
        manifest_path = out / "extension.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest.setdefault("networking", {})["outboundHosts"] = env["hosts"]
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def build(out_dir, bridge, env=None, make_zip=False, package=PACKAGE):
    """Copies the package to out_dir/<id> with the bridge; returns that folder (and the zip when asked)."""
    manifest = json.loads((package / "extension.json").read_text(encoding="utf-8"))
    out = pathlib.Path(out_dir) / manifest["id"]
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(package, out, ignore=shutil.ignore_patterns(".*", "__pycache__", "node_modules"))
    bridge_path = pathlib.Path(bridge) if bridge else None
    if bridge_path is None or not bridge_path.is_file():
        if not (out / BRIDGE).is_file():
            raise SystemExit(f"Pass --bridge: the path of unrealcanvas-bridge.js (every Unreal Canvas draft has one in panel/).")
    else:
        shutil.copyfile(bridge_path, out / BRIDGE)
    if env:
        retarget(out, env)
    archive = None
    if make_zip:
        archive = pathlib.Path(out_dir) / f"{manifest['id']}-{manifest['version']}.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(out.rglob("*")):
                if path.is_file():
                    zf.write(path, path.relative_to(out).as_posix())
    return out, archive


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    sub.add_parser("models")
    b = sub.add_parser("build")
    b.add_argument("--out", required=True)
    b.add_argument("--bridge")
    b.add_argument("--zip", action="store_true")
    b.add_argument("--env")
    b.add_argument("--api")
    b.add_argument("--issuer")
    b.add_argument("--client-id")
    b.add_argument("--app")
    b.add_argument("--host", action="append")
    args = parser.parse_args(argv)

    if args.command == "check":
        problems = check()
        for problem in problems:
            print(problem)
        print("canvas/scenario.canvas: " + ("ok" if not problems else f"{len(problems)} problem(s)"))
        return 1 if problems else 0
    if args.command == "models":
        print(write_models())
        return 0
    problems = check()
    if problems:
        print("\n".join(problems))
        return 1
    out, archive = build(args.out, args.bridge, environment(args), args.zip)
    print(out)
    if archive:
        print(archive)
    return 0


if __name__ == "__main__":
    sys.exit(main())
