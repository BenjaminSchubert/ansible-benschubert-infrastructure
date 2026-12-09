DOCUMENTATION = """
---
module: authentik_outpost

short_description: Allows administration of Authentik outposts

description:
  - This module allows the administration of Authentik outposts via the
    Authentik API.
  - See https://docs.goauthentik.io/docs/add-secure-apps/outposts/
  - For connecting providers to outposts, please see
    benschubert.infrastructure.authentik_outpost_providers

options:
  name:
    description:
      - The name of the outpost to configure
    type: str
    required: true
  config:
    description:
      - The configuration for the outpost
    type: dict

extends_documentation_fragment:
  - benschubert.infrastructure.authentik
  - benschubert.infrastructure.authentik.stateful

author:
  - Benjamin Schubert (@benjaminschubert)
"""

EXAMPLES = """
- name: Set the builtin's embedded outpost host's URL
  benschubert.infrastructure.authentik_outpost:
    authentik_token: <my-secret-token>
    authentik_url: https://authentik.test/
    name: authentik Embedded Outpost
    config:
      authentik_host: https://authentik.test/

- name: Delete the builtin's embedded outpost
  benschubert.infrastructure.authentik_outpost:
    authentik_token: <my-secret-token>
    authentik_url: https://authentik.test/
    state: absent
    name: authentik Embedded Outpost
"""

RETURN = """
data:
  description: The information returned by the Authentik API for the outpost
  returned: always
  type: dict
  sample:
    config:
      authentik_host: https://authentik.test
    name: authentik Embedded Outpost
    pk: <pk>
    providers:
      - 1
    providers_obj: <...>
    type: proxy
"""

from typing import NoReturn

from ansible.module_utils.basic import AnsibleModule

from ..module_utils.authentik import execute, get_base_arguments  # noqa: TID252

RESOURCE_OPTIONS = {
    "name": {"type": "str", "required": True},
    "config": {"type": "dict"},
}


def main() -> NoReturn:
    module = AnsibleModule(
        argument_spec=get_base_arguments() | RESOURCE_OPTIONS,
        required_if=[["state", "present", ["config"]]],
        supports_check_mode=True,
    )

    outpost = {key: module.params[key] for key in RESOURCE_OPTIONS}
    name = outpost["name"]

    execute(
        module,
        "/api/v3/outposts/instances/",
        "pk",
        {"name__iexact": name},
        outpost,
        state=module.params["state"],
    )


if __name__ == "__main__":
    main()
