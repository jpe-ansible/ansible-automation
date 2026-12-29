# Ansible Automation

This repository deploys the automation and AI services of the homelab from the
published infrastructure inventory: seven services in containers. It holds
playbooks, a thin inventory and our values. The roles come from collections.

| Service | Play | Hosts |
| --- | --- | --- |
| n8n, workflow automation | `playbooks/site.yml`, tag `n8n_docker` | `n8n_group` |
| Hatchet, batch workflows | `playbooks/site.yml`, tag `hatchet_docker`; tag `hatchet_fanout_run` starts one run and runs only on request | `docker_ai_group` |
| Dify, the LLMOps platform | `playbooks/site.yml`, tag `dify_docker` | `dify_group` |
| LangGraph, the server and Agent Chat UI | `playbooks/site.yml`, tag `langgraph_docker` | `langgraph_group` |
| Langflow | `playbooks/site.yml`, tag `langflow_docker` | `langflow_group` |
| Crawl4AI, the web crawling API | `playbooks/site.yml`, tag `crawl4ai_docker` | `crawl4ai_group` |
| Search service | `playbooks/site.yml`, tag `searxng_docker` | `searxng_group` |
| VPN exit; the play compares both public addresses through an IP echo service | `playbooks/site.yml`, tag `vpn_exit_docker` | `vpn_exit_group` |
| Hatchet kill test A | the kill test playbook in `playbooks/`, not part of `site.yml` | the two guests that carry its tag |
| Sim evaluation | `playbooks/specialist-eval.yml`, tags `sim_docker`, `specialist-eval`; not part of `site.yml` | `sim_eval_group` |
| Package upgrade of the guests, one after another; it stops at the first that fails | `playbooks/upgrade.yml`, not part of `site.yml` | the service groups |

## Installation

Install the collections and roles in the Nix development shell:

```sh
nix develop --command ansible-galaxy collection install -r requirements.yml -p .ansible/collections
nix develop --command ansible-galaxy role install -r requirements.yml
```

## Usage

Run the site playbook for one service:

```sh
nix develop --command ansible-playbook playbooks/site.yml --limit n8n_group,localhost --check --diff
```

`inventory/load_tofu.yml` adds the hosts at the start of each run. The shared
role `dryvist.homelab.inventory_resolve` picks each container's connection.

## Adding a service

1. Name its group and tags in `inventory/load_tofu.yml`.
2. Add the group to `service_guests` in `inventory/hosts.yml`.
3. Add its play to `playbooks/site.yml` and its values to `inventory/group_vars/`.

`--tags dify_agent_import` imports the Dify agents and changes no container. `--skip-tags dify_agent_import` skips Dify
altogether.

## Checks and environment variables

The check rows are the test files and the playbook that `pytest` and
`ansible-playbook` run; the lint rows are the hooks in
`.pre-commit-config.yaml`. `tests/test_n8n_docker_router_key.py` and
`tests/verify_inventory.yml` need the collections of `requirements.yml`; every
other check reads this repository alone. The variable rows are every name `inventory/` and `playbooks/` read, found with
`git grep -n "lookup('env'\|lookup('ansible.builtin.env')" inventory playbooks`.

| Entry | Where | What it covers |
| --- | --- | --- |
| `tests/test_automation_values.py` | check, `pytest` | secrets first, failure isolation, groups, no login on a redirect, `dify_agent_import` on single steps |
| `tests/test_hatchet_deployment.py` | check, `pytest` | container groups, the database host, the cookie secrets, the opt-in fan-out run |
| `tests/test_hatchet_kill*.py` | check, `pytest` | the kill test: target, restore, tokens, timing, guards, and which files name its secret domain |
| `tests/test_n8n_docker_router_key.py` | check, `pytest`, needs `jacobpevans.apps` | n8n authenticates with its own scoped router key |
| `tests/verify_inventory.yml` | check, `ansible-playbook`, needs the collections | the loader resolves an inventory; every default and value renders |
| `yamllint` | lint, pre-commit | YAML syntax and style to 120 columns |
| `ansible-lint` | lint, pre-commit | playbooks and inventory |
| `markdownlint-cli2` | lint, pre-commit | Markdown prose to 160 columns |
| `no-old-secret-mounts` | lint, pre-commit | rejects literal old OpenBao mount paths |
| `no-scripts` | lint, pre-commit | rejects standalone scripts outside `tests/` |
| `trailing-whitespace`, `end-of-file-fixer`, `check-yaml`, `check-added-large-files` | lint, pre-commit | file hygiene |
| `BAO_ADDR` | `playbooks/tasks/automation_secrets.yml`, `inventory/group_vars/dify_group.yml` | OpenBao settings read, Dify's fallback address |
| `BAO_CACERT` | `inventory/group_vars/all.yml` | trust bundle for OpenBao clients, `openbao_ca_path` |
| `BAO_TOKEN` | `playbooks/tasks/automation_secrets.yml` | reads the platform settings document of machine logins |
| `DIFY_PR_AUTOMATION_REPOS` | `inventory/group_vars/dify_group.yml` | repositories the PR-automation app watches |
| `DIFY_PRIVATE_AGENT_DSLS` | `inventory/group_vars/dify_group.yml` | private agent DSL documents, as JSON |
| `DIFY_PRIVATE_AGENT_DSL_TOKEN` | `inventory/group_vars/dify_group.yml` | token that pulls those DSLs |
| `DIFY_PRIVATE_AGENT_MCP_PROVIDERS` | `inventory/group_vars/dify_group.yml` | extra MCP providers, as JSON |
| `DIFY_PRIVATE_AGENT_TOOL_PROVIDERS` | `inventory/group_vars/dify_group.yml` | extra tool providers, as JSON |
| `DIFY_PRIVATE_PUBLISH_AGENT_MCP_APPS` | `inventory/group_vars/dify_group.yml` | published MCP apps, as JSON |
| `DIFY_SECRET_KEY` | `inventory/group_vars/dify_group.yml` | fallback when the secret store has no Dify secret key |
| `DIFY_VIKUNJA_CLERK_ALLOWED_PROJECTS` | `inventory/group_vars/dify_group.yml` | clerk write scope, as JSON |
| `DIFY_VIKUNJA_CLERK_DENIED_PROJECTS` | `inventory/group_vars/dify_group.yml` | clerk denials, as JSON |
| `DIFY_VIKUNJA_CLERK_INBOX_PROJECT_ID` | `inventory/group_vars/dify_group.yml` | clerk inbox project |
| `DIFY_VIKUNJA_TRIAGE_ALLOWED_PROJECTS` | `inventory/group_vars/dify_group.yml` | triage scope, as JSON |
| `DIFY_VIKUNJA_TRIAGE_DENIED_PROJECTS` | `inventory/group_vars/dify_group.yml` | triage denials, as JSON |
| `DIFY_VIKUNJA_TRIAGE_RANK_ONLY_PROJECTS` | `inventory/group_vars/dify_group.yml` | projects triage ranks but never writes |
| `DIFY_VIKUNJA_TRIAGE_READONLY_PROJECTS` | `inventory/group_vars/dify_group.yml` | projects triage reads only |
| `N8N_ENCRYPTION_KEY` | `inventory/group_vars/n8n_group.yml` | fallback when the secret store has no n8n encryption key |
| `OPENBAO_SEED_WRITER_TOKEN` | `inventory/group_vars/all.yml` | writer token that stores the keys the Dify role generates |
| `POSTGRES_APPS_PRIMARY_HOST` | `inventory/group_vars/all.yml` | apps-tier primary, default `postgres-apps` |
| `POSTGRES_PRIMARY_HOST` | `inventory/group_vars/all.yml` | empty for single-primary, a guest name for streaming replication |
| `PROXMOX_SSH_KEY_PATH` | the kill test playbook | key for the node read of live container placement |
| `PROXMOX_SUBDOMAIN` | `service_guests.yml`, `dify_group.yml`, the kill test playbook | ingress subdomain every fronted vhost lives under |
| `SECRET_STORE_ADDR` | `inventory/group_vars/dify_group.yml` | OpenBao address handed to the Dify apps |
| `SECRET_STORE_KV_MOUNT` | `all.yml`, `automation_secrets.yml` | KV mount of the settings document and the domains, default `secret` |
| `TOFU_INVENTORY_PATH` | the kill test playbook | must be empty, so the kill test uses the published inventory |

## Validate

```sh
nix develop --command env PROXMOX_SUBDOMAIN=example.test TOFU_INVENTORY_PATH="$PWD/tests/fixtures/inventory.json" ansible-playbook tests/verify_inventory.yml
nix develop --command python3 -m pytest tests
nix develop --command pre-commit run --all-files
```
