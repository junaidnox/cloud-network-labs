import unittest
import yaml
from review import ROOT, decision, findings


class Boundaries(unittest.TestCase):
    def setUp(self):
        text = (ROOT / "kubernetes/orders.yaml").read_text()
        self.app, self.policy = yaml.safe_load_all(text)

    def test_fixture(self):
        self.assertFalse(list(findings(self.app, self.policy)))

    def test_unrestricted_source(self):
        self.policy["spec"]["ingress"][0].pop("from")
        self.assertTrue(list(findings(self.app, self.policy)))

    def test_privileged_container(self):
        pod = self.app["spec"]["template"]["spec"]
        pod["containers"][0]["securityContext"]["privileged"] = True
        self.assertTrue(list(findings(self.app, self.policy)))

    def test_empty_allowlist(self):
        self.assertEqual(decision([], "10.42.1.9", 5432), "DENY")

    def test_source_and_port(self):
        rules = [{"protocol": "TCP", "source": "10.42.1.0/24", "port": 5432}]
        self.assertEqual(decision(rules, "10.42.1.9", 5432), "ALLOW")
        self.assertEqual(decision(rules, "10.42.1.9", 5433), "DENY")
        self.assertEqual(decision(rules, "10.42.2.9", 5432), "DENY")
