# Who can reach the orders database?

[![Lab checks](https://github.com/junaidnox/cloud-network-labs/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/junaidnox/cloud-network-labs/actions/workflows/checks.yml)

This lab describes one intended connection at three layers. AWS Terraform uses security group references, a Huawei Cloud VPC exercise checks an IPv4 allowlist, and Kubernetes selects the client by pod label. Each layer uses different evidence to identify the caller.

```mermaid
flowchart LR
    A[Orders service] -->|TCP 5432 allowed| D[(Database)]
    B[Other client] -.->|Denied by lab policy| X[No matching rule]
    C[Orders on TCP 443] -.-> X
```

## Reproduce the checks

Use Python 3.10 or later in a virtual environment and Terraform 1.12.2. The mock provider runs locally without cloud credentials. Terraform downloads its provider during initialization.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python review.py
terraform -chdir=aws init -backend=false
terraform -chdir=aws validate
terraform -chdir=aws test
```

| Boundary | Expected behavior | What to inspect |
| --- | --- | --- |
| [AWS VPC](aws/main.tf) | App egress and DB ingress reference opposite security groups on TCP 5432. | [Mock assertions](aws/baseline.tftest.hcl) check rule direction, ports and public IPv4 assignment. |
| [Huawei Cloud VPC](huawei/flows.json) | Allow 10.42.1.9 to port 5432. Deny 10.42.2.9 and the wrong port. | The local model assumes one IPv4 TCP allowlist and default deny. Review overlapping groups, rule priorities and routing separately. |
| [Kubernetes](kubernetes/orders.yaml) | Only same-namespace orders pods match the example database ingress rule. | The fixture uses a pause container for static review. Tests check token mounting, non-root execution, seccomp, capabilities and ingress. |

## Review exercise

In a local copy remove the ingress source selector. Run the checker and inspect its failure. Restore the selector and repeat. The tests also simulate a privileged container. The checks target this exact fixture. A live cluster needs an enforcing network plugin, a database workload and connectivity tests. Other policies may allow additional traffic.

[Huawei Cloud security groups](https://support.huaweicloud.com/intl/en-us/usermanual-vpc/en-us_topic_0073379079.html) · [Kubernetes network policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [Terraform mocks](https://developer.hashicorp.com/terraform/language/tests/mocking)
