DOCUMENTATION = """
---
module: authentik_group

short_description: Allows administration of Authentik groups

description:
  - This module allows the administration of Authentik groups via the
    Authentik API.
  - See https://docs.goauthentik.io/docs/users-sources/groups/

options:
  name:
    description:
      - The name of the group
      - Will be used to find the right group to create, delete or update.
    required: true
    type: str

extends_documentation_fragment:
  - benschubert.infrastructure.authentik
  - benschubert.infrastructure.authentik.stateful

author:
  - Benjamin Schubert (@benjaminschubert)
"""

EXAMPLES = """
- name: Create a group named 'Grafana Admins'
  benschubert.infrastructure.authentik_group:
    authentik_token: <my-secret-token>
    authentik_url: https://authentik.test/
    name: Grafana Admins

- name: Delete the group named 'Grafana Admins'
  benschubert.infrastructure.authentik_group:
    authentik_token: <my-secret-token>
    authentik_url: https://authentik.test/
    state: absent
    name: Grafana Admins
"""

RETURN = """
data:
  description: The information returned by the Authentik API
  returned: always
  type: dict
  sample:
    name: Grafana Admins
    is_superuser: false
    pk: <pk>
    users:
      - 1
      - 2
"""


from typing import NoReturn

from ansible.module_utils.basic import AnsibleModule

from ..module_utils.authentik import execute, get_base_arguments  # noqa: TID252

RESOURCE_OPTIONS = {
    "name": {"type": "str", "required": True},
}


def main() -> NoReturn:
    module = AnsibleModule(
        argument_spec=get_base_arguments() | RESOURCE_OPTIONS,
        supports_check_mode=True,
    )

    group = {key: module.params[key] for key in RESOURCE_OPTIONS}

    execute(
        module,
        "/api/v3/core/groups/",
        "pk",
        {"name": group["name"]},
        group,
        state=module.params["state"],
    )


if __name__ == "__main__":
    main()
