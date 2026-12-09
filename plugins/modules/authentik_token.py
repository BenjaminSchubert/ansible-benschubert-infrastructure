DOCUMENTATION = """
---
module: authentik_token

short_description: Allows administration of Authentik tokens

description:
  - This module allows the administration of Authentik tokens via the
    Authentik API.
  - See https://docs.goauthentik.io/docs/add-secure-apps/providers/oauth2/client_credentials

options:
  identifier:
    description:
      - The unique identifier for the token
    required: true
    type: str
  intent:
    description:
      - "The intended usage for the token:"
      - "C(app_password): for authenticating against other applications"
      - "C(api): for authenticating with the Authentik API"
    type: str
    choices: [app_password, api]
  user:
    description:
      - The primary key of the user owning the token
    type: int
  description:
    description:
      - A description to attach to the token
    type: str
  expiring:
    description:
      - Whether the token expires or not
    type: bool
    default: true

extends_documentation_fragment:
  - benschubert.infrastructure.authentik
  - benschubert.infrastructure.authentik.stateful

author:
  - Benjamin Schubert (@benjaminschubert)
"""

EXAMPLES = """
- name: Create a token for user 2
  benschubert.infrastructure.authentik_token:
    authentik_token: <my-secret-token>
    authentik_url: https://authentik.test/
    identifier: my-test-token
    intent: app_password
    user: 2
    description: A token used during tests
    expiring: false

- name: Delete the token for user 2
  benschubert.infrastructure.authentik_token:
    authentik_token: <my-secret-token>
    authentik_url: https://authentik.test/
    state: absent
    identifier: my-test-token
"""

RETURN = """
data:
  description: The information returned by the Authentik API
  returned: always
  type: dict
  sample:
    description: A token used during tests
    expiring: false
    identifier: my-test-token
    user: 6
    intent: app_password
"""


from typing import NoReturn

from ansible.module_utils.basic import AnsibleModule

from ..module_utils.authentik import execute, get_base_arguments  # noqa: TID252

RESOURCE_OPTIONS = {
    "identifier": {"type": "str", "required": True},
    "intent": {
        "type": "str",
        "choices": ["app_password", "api"],
    },
    "user": {"type": "int"},
    "description": {"type": "str", "required": False},
    "expiring": {"type": "bool", "default": True},
}


def main() -> NoReturn:
    module = AnsibleModule(
        argument_spec=get_base_arguments() | RESOURCE_OPTIONS,
        required_if=[["state", "present", ["intent", "user"]]],
        supports_check_mode=True,
    )

    token = {key: module.params[key] for key in RESOURCE_OPTIONS}

    execute(
        module,
        "/api/v3/core/tokens/",
        "identifier",
        None,
        token,
        state=module.params["state"],
    )


if __name__ == "__main__":
    main()
