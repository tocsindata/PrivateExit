import unittest
import tempfile
import base64
from pathlib import Path
from unittest.mock import patch
import privateexit as px
from types import SimpleNamespace

K = base64.b64encode(bytes(range(32))).decode()
SAMPLE = f"""[Interface]
PrivateKey = {K}
Address = 10.2.0.2/32, fd00::2/128
DNS = 10.2.0.1
[Peer]
PublicKey = {K}
AllowedIPs = 0.0.0.0/0, ::/0
Endpoint = 1.1.1.1:51820
"""


class Test(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.source = self.path / "source.conf"
        self.source.write_text(SAMPLE)
        self.args = SimpleNamespace(mode="proton", proton=self.source,
                                    output=self.path / "px.conf", dns="proton")

    def test_resolvers(self):
        for name, dns in px.DNS.items():
            self.args.dns = name
            px.provision(self.args)
            data = self.args.output.read_text()
            self.assertIn("DNS = " + (dns or "10.2.0.1"), data)
            self.assertIn("0.0.0.0/0, ::/0", data)
            with self.assertRaises(FileExistsError):
                px.provision(self.args)
            self.args.output.unlink()

    def test_reject(self):
        for data in [SAMPLE + "PostUp = false", SAMPLE.replace(K, "bad"),
                     SAMPLE.replace("1.1.1.1", "169.254.169.254"),
                     SAMPLE.replace("0.0.0.0/0", "10.0.0.0/8")]:
            self.source.write_text(data)
            with self.assertRaises(ValueError):
                px.proton(self.source)

    def test_gateway(self):
        for mode in ["lightsail", "lightsail-proton"]:
            root = self.path / mode
            self.args.mode = mode
            self.args.ip = "8.8.8.8"
            self.args.output = Path("PrivateExit.conf")
            if mode == "lightsail":
                self.args.proton = None
                self.args.dns = "cloudflare-family"
            else:
                self.args.proton = self.source
                self.args.dns = "proton"
            with patch.object(px, "ROOT", root), patch.object(px, "run", return_value=K), \
                    patch.object(px, "deploy"):
                px.provision(self.args)
                self.assertEqual((root / "up.conf").exists(), mode != "lightsail")
                self.assertIn("8.8.8.8:51820", (root / "PrivateExit.conf").read_text())

    def test_guard(self):
        rules = px.firewall("pxup")
        self.assertIn("policy drop", rules)
        self.assertIn("169.254.0.0/16", rules)
        self.assertNotIn("eth0", rules)
        with self.assertRaises(ValueError):
            px.firewall('bad"dev')
