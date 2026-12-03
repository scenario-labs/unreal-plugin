# Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
"""Tests of tools/canvas.py: the Unreal Canvas extension's checks and builds."""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import canvas  # noqa: E402


class CanvasPackageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.package = self.tmp / "scenario.canvas"
        shutil.copytree(canvas.PACKAGE, self.package, ignore=shutil.ignore_patterns("unrealcanvas-bridge.js"))

    def edit(self, relative, change):
        path = self.package / relative
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def problems(self):
        return "\n".join(canvas.check(self.package))

    def test_the_shipped_package_is_valid(self):
        self.assertEqual(canvas.check(canvas.PACKAGE), [])

    def test_ids_must_sit_under_the_extension_id(self):
        self.edit("schemas/services/gpt-image-2-5-flare.json", lambda d: d.update(id="gpt-image"))
        self.assertIn("must start with 'scenario.canvas.'", self.problems())

    def test_a_service_may_only_name_the_extension_own_sign_in(self):
        self.edit("schemas/services/tripo-p2.json", lambda d: d.update(auth="fal-key"))
        self.assertIn("names sign-in 'fal-key'", self.problems())

    def test_every_output_format_needs_a_download(self):
        self.edit("schemas/services/meshy-7-1.json", lambda d: d.update(outputMediaRequirements={"mesh": "scenario-asset:usd"}))
        self.assertIn("no schemas/media-out file", self.problems())

    def test_a_sign_in_never_holds_a_secret(self):
        self.edit("schemas/auth/account.json", lambda d: d["oauth"].update(clientSecret="x"))
        self.assertIn("never holds a client secret", self.problems())

    def test_an_installed_copy_may_not_call_this_computer(self):
        self.edit("schemas/services/skybox-gpt.json", lambda d: d["transport"]["submit"].update(url="http://127.0.0.1:8188/run"))
        self.assertIn("address on this computer", self.problems())

    def test_at_most_eight_outbound_hosts(self):
        self.edit("extension.json", lambda d: d["networking"].update(outboundHosts=[f"h{i}.example.com" for i in range(9)]))
        self.assertIn("at most 8", self.problems())

    def test_menus_name_commands_the_extension_adds(self):
        self.edit("extension.json", lambda d: d["contributions"]["menus"]["app.toolbar"].append({"command": "nope"}))
        self.assertIn("names command 'nope'", self.problems())

    def test_the_models_tab_follows_the_services(self):
        self.edit("schemas/services/seedance-2-5.json", lambda d: d.update(label="Seedance 2.6"))
        self.assertIn("panel/models.json: out of step", self.problems())
        canvas.write_models(self.package)
        self.assertEqual(canvas.check(self.package), [])
        rows = json.loads((self.package / "panel" / "models.json").read_text(encoding="utf-8"))
        self.assertIn({"label": "Seedance 2.6", "category": "video-generator", "model": "model_bytedance-seedance-2-5"}, rows)

    def test_a_build_adds_the_bridge_and_can_point_at_another_environment(self):
        bridge = self.tmp / "unrealcanvas-bridge.js"
        bridge.write_text("// bridge\n", encoding="utf-8")
        env = {"api": "https://api.test.example.com/v1", "issuer": "https://id.test.example.com", "clientId": "client-test",
               "app": "https://app.test.example.com", "hosts": ["*.test.example.com"]}
        out, archive = canvas.build(self.tmp / "out", bridge, env, make_zip=True, package=self.package)
        self.assertTrue((out / "panel" / "unrealcanvas-bridge.js").is_file())
        account = json.loads((out / "schemas" / "auth" / "account.json").read_text(encoding="utf-8"))
        self.assertEqual(account["oauth"]["clientId"], "client-test")
        self.assertEqual(account["oauth"]["discoveryUrl"], "https://id.test.example.com/.well-known/oauth-authorization-server")
        service = (out / "schemas" / "services" / "gpt-image-2-5-flare.json").read_text(encoding="utf-8")
        self.assertIn("https://api.test.example.com/v1/generate/custom/", service)
        self.assertNotIn("api.cloud.scenario.com", service)
        config = (out / "panel" / "config.js").read_text(encoding="utf-8")
        self.assertIn("clientId: 'client-test'", config)
        self.assertIn("app: 'https://app.test.example.com'", config)
        manifest = json.loads((out / "extension.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["networking"]["outboundHosts"], ["*.test.example.com"])
        self.assertEqual(archive.name, "scenario.canvas-0.1.0.zip")
        with zipfile.ZipFile(archive) as zf:
            self.assertIn("extension.json", zf.namelist())
            self.assertIn("panel/unrealcanvas-bridge.js", zf.namelist())

    def test_a_build_without_the_bridge_says_where_to_find_it(self):
        with self.assertRaises(SystemExit) as raised:
            canvas.build(self.tmp / "out", None, package=self.package)
        self.assertIn("unrealcanvas-bridge.js", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
