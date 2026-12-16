"""Review a lab's inbound TCP allowlist and Kubernetes workload settings."""
import json
from ipaddress import ip_address, ip_network
from pathlib import Path

import yaml

ROOT = Path(__file__).parent


def decision(rules, source, port):
    for rule in rules:
        if rule["protocol"] != "TCP":
            raise ValueError("This exercise supports TCP only")
        if port == rule["port"] and ip_address(source) in ip_network(rule["source"]):
            return "ALLOW"
    return "DENY"


def findings(deployment, policy):
    template = deployment["spec"]["template"]
    pod = template["spec"]
    context = pod.get("securityContext", {})
    if pod.get("automountServiceAccountToken") is not False:
        yield "Disable automatic token mounting"
    if context.get("runAsNonRoot") is not True:
        yield "Require non-root execution"
    if context.get("seccompProfile", {}).get("type") != "RuntimeDefault":
        yield "Require the runtime default seccomp profile"
    for section in ("containers", "initContainers"):
        for container in pod.get(section, []):
            sc = container.get("securityContext", {})
            if (sc.get("privileged") or sc.get("allowPrivilegeEscalation") is not False
                    or sc.get("readOnlyRootFilesystem") is not True
                    or "ALL" not in sc.get("capabilities", {}).get("drop", [])
                    or sc.get("capabilities", {}).get("add")):
                yield f"Review container security for {container['name']}"
    allowed = {"from": [{"podSelector": {"matchLabels": {"app": "orders"}}}],
               "ports": [{"protocol": "TCP", "port": 5432}]}
    spec = policy["spec"]
    if (spec.get("podSelector") != {"matchLabels": {"app": "database"}}
            or spec.get("ingress") != [allowed]
            or template["metadata"]["labels"].get("app") != "orders"):
        yield "Database ingress must select orders on TCP 5432 only"


if __name__ == "__main__":
    case = json.loads((ROOT / "huawei/flows.json").read_text())
    problems = []
    for flow in case["cases"]:
        outcome = decision(case["rules"], flow["source"], flow["port"])
        print(flow["source"], flow["port"], outcome)
        if outcome != flow["expected"]:
            problems.append(f"Unexpected decision for {flow}")
    manifests = (ROOT / "kubernetes/orders.yaml").read_text()
    problems.extend(findings(*yaml.safe_load_all(manifests)))
    if problems:
        raise SystemExit("\n".join(problems))
    print("Flow expectations and workload checks passed")
