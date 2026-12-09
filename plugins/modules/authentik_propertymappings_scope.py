DOCUMENTATION = """
---
module: authentik_propertymappings_scope

short_description: Allows administration of Authentik scope propertymappings

description:
  - This module allows the administration of Authentik scope propertymappings
    via the Authentik API.
  - See https://docs.goauthentik.io/docs/add-secure-apps/providers/property-mappings/

options:
  description:
    description:
      - Describe what this scope is for
    type: str
  expression:
    description:
      - The actual implementation
    type: str
  name:
    description:
      - The name of the scope as shown in Authentik
    type: str
    required: true
  scope_name:
    description:
      - The name of the scope as claimed by the client
    type: str

extends_documentation_fragment:
  - benschubert.infrastructure.authentik
  - benschubert.infrastructure.authentik.stateful

author:
  - Benjamin Schubert (@benjaminschubert)
"""

EXAMPLES = """
- name: Create a scope named 'nextcloud_quota'
  benschubert.infrastructure.authentik_propertymappings_scope:
    authentik_token: <my-secret-token>
    authentik_url: https://authentik.test/
    name: Nextcloud quota
    scope_name: nextcloud_quota
    description: Scope representing available quota for Nextcloud usage
    expression: "return {'quota': user.group_attributes().get('nextcloud_quota', '10 GB')}"

- name: Delete the scope named 'nextcloud_quota'
  benschubert.infrastructure.authentik_propertymappings_scope:
    authentik_token: <my-secret-token>
    authentik_url: https://authentik.test/
    state: absent
    name: Nextcloud quota
"""

RETURN = """
data:
  description: The information returned by the Authentik API
  returned: always
  type: dict
  sample:
    name: Nextcloud quota
    scope_name: nextcloud_quota
    description: Scope representing available quota for Nextcloud usage
    expression: "return {'quota': user.group_attributes().get('nextcloud_quota', '10 GB')}"
"""


from typing import NoReturn

from ansible.module_utils.basic import AnsibleModule

from ..module_utils.authentik import execute, get_base_arguments  # noqa: TID252

RESOURCE_OPTIONS = {
    "description": {"type": "str"},
    "expression": {"type": "str"},
    "name": {"type": "str", "required": True},
    "scope_name": {"type": "str"},
}


def main() -> NoReturn:
    module = AnsibleModule(
        argument_spec=get_base_arguments() | RESOURCE_OPTIONS,
        required_if=[
            ["state", "present", ["description", "expression", "scope_name"]]
        ],
        supports_check_mode=True,
    )

    scope = {key: module.params[key] for key in RESOURCE_OPTIONS}

    execute(
        module,
        "/api/v3/propertymappings/provider/scope/",
        "pk",
        {"name": scope["name"]},
        scope,
        state=module.params["state"],
    )


if __name__ == "__main__":
    main()
