DOCUMENTATION = """
---
module: authentik_provider_oauth2

short_description: Allows administration of Authentik OAuth2 providers

description:
  - This module allows the administration of Authentik Oauth2 providers via the
    Authentik API.
  - See https://docs.goauthentik.io/docs/add-secure-apps/providers/oauth2/

options:
  authorization_flow:
    description:
      - The slug for the authorization flow used to authorize connecting
        to the connected application
    type: str
  grant_types:
    description:
      - The types of grants that the oauth2 application can ask for.
      - Any of C(authorization_code), C(implicit), C(hybrid),
        C(refresh_token), C(client_credentials), C(password),
        C(urn:ietf:params:oauth:grant-type:device_code)
    type: list
    elements: str
  invalidation_flow:
    description:
      - The slug for the invalidation flow used to invalidate a session
    type: str
  name:
    description: The name to give to the provider
    type: str
    required: true
  redirect_uris:
    description:
      - The URIs that are valid redirection targets after login.
      - "This must be a dictionary of the form {url: <url>, matching_mode: 'strict' or 'regex'}"
    type: list
    elements: dict
  property_mappings:
    description:
      - The ids of the scopes to give to this application.
      - See M(benschubert.infrastructure.authentik_propertymappings_scope_info)
        for how to retrieve scopes by name more easily
    type: list
    elements: str
  signing_key:
    description:
      - The primary key of the signing key to use for signing those entries
    type: str
  sub_mode:
    description:
      - The mode for the OAuth sub information
    type: str
    default: hashed_user_id
    choices:
      - hashed_user_id
      - user_id
      - user_uuid
      - user_username
      - user_email
      - user_upn

extends_documentation_fragment:
  - benschubert.infrastructure.authentik
  - benschubert.infrastructure.authentik.stateful

author:
  - Benjamin Schubert (@benjaminschubert)
"""

EXAMPLES = """
- name: Configure a provider for Grafana
  benschubert.infrastructure.authentik_provider_oauth2:
    authentik_token: <my-secret-token>
    authentik_url: https://authentik.test/
    name: grafana-
    authorization_flow: only-admin-authorization
    redirect_uris:
      - url: https://grafana.test/login/generic_oauth
        matching_mode: strict
    property_mappings:
      - <email_mapping>.pk
      - <openid_mapping>.pk
      - <profile_mapping>.pk
    signing_key: <certificate>.pk

- name: Delete the provider for Grafana
  benschubert.infrastructure.authentik_provider_oauth2:
    authentik_token: <my-secret-token>
    authentik_url: https://authentik.test/
    state: absent
    name: grafana-
"""

RETURN = """
data:
  description: The information returned by the Authentik API for the provider
  returned: always
  type: dict
  sample:
    access_token_validity: hours=1
    assigned_application_name: Grafana's dashboard
    assigned_application_slug: grafana-dashboard
    authorization_flow: <pk>
    component: ak-provider-oauth2-form
    name: benschubert-infrastructure-grafana
    pk: 1
"""


from typing import Any, NoReturn

from ansible.module_utils.basic import AnsibleModule

from ..module_utils.authentik import execute, get_base_arguments  # noqa: TID252

RESOURCE_OPTIONS = {
    "name": {"type": "str", "required": True},
    "authorization_flow": {"type": "str"},
    "grant_types": {
        "type": "list",
        "elements": "str",
    },
    "invalidation_flow": {"type": "str"},
    "property_mappings": {
        "type": "list",
        "elements": "str",
    },
    "redirect_uris": {
        "type": "list",
        "elements": "dict",
    },
    "signing_key": {"type": "str"},
    "sub_mode": {
        "type": "str",
        "choices": [
            "hashed_user_id",
            "user_id",
            "user_uuid",
            "user_username",
            "user_email",
            "user_upn",
        ],
        "default": "hashed_user_id",
    },
}


def _normalize_redirect_uris(
    uris: list[dict[str, Any]],
) -> list[dict[str, str]]:
    return sorted(
        (
            {"url": uri["url"], "matching_mode": uri["matching_mode"]}
            for uri in uris
        ),
        key=lambda uri: uri["url"],
    )


def _compare(
    existing: dict[str, Any] | None, final: dict[str, Any] | None
) -> bool:
    if existing is not None:
        existing["property_mappings"] = sorted(existing["property_mappings"])
        existing["redirect_uris"] = _normalize_redirect_uris(
            existing["redirect_uris"]
        )
    if final is not None:
        final["property_mappings"] = sorted(final["property_mappings"])
        final["redirect_uris"] = _normalize_redirect_uris(
            final["redirect_uris"]
        )
    return existing == final


def main() -> NoReturn:
    module = AnsibleModule(
        argument_spec=get_base_arguments() | RESOURCE_OPTIONS,
        required_if=[
            [
                "state",
                "present",
                [
                    "authorization_flow",
                    "grant_types",
                    "invalidation_flow",
                    "property_mappings",
                    "redirect_uris",
                    "signing_key",
                ],
            ]
        ],
        supports_check_mode=True,
    )

    provider = {key: module.params[key] for key in RESOURCE_OPTIONS}
    name = provider["name"]

    execute(
        module,
        "/api/v3/providers/oauth2/",
        "pk",
        {"name": name},
        provider,
        state=module.params["state"],
        compare=_compare,
    )


if __name__ == "__main__":
    main()
