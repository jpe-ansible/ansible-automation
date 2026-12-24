# Ansible Automation

This repository deploys the automation and AI services of the homelab from the
published infrastructure inventory: five services in containers. It holds
playbooks, a thin inventory and our values. The roles come from collections.

| Service | Play | Hosts |
| --- | --- | --- |
| n8n, workflow automation | `playbooks/site.yml`, tag `n8n_docker` | `n8n_group` |
| Hatchet, batch workflows | `playbooks/site.yml`, tag `hatchet_docker`; tag `hatchet_fanout_run` starts one run and runs only on request | `docker_ai_group` |
| Dify, the LLMOps platform | `playbooks/site.yml`, tag `dify_docker` | `dify_group` |
| LangGraph, the server and Agent Chat UI | `playbooks/site.yml`, tag `langgraph_docker` | `langgraph_group` |
| Crawl4AI, the web crawling API | `playbooks/site.yml`, tag `crawl4ai_docker` | `crawl4ai_group` |

## Installation

Install the collections in the Nix development shell:

```sh
nix develop --command ansible-galaxy collection install -r requirements.yml -p .ansible/collections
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
2. Add its play to `playbooks/site.yml` and its values to `inventory/group_vars/`.

## Runtime environment variable names

- `BAO_ADDR`
- `BAO_CACERT`
- `BAO_TOKEN`
- `CRAWL4AI_API_TOKEN`
- `DIFY_ADMIN_EMAIL`
- `DIFY_ADMIN_PASSWORD`
- `DIFY_AGENT_API_TOKEN`
- `DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN`
- `DIFY_AGENT_SERVER_SECRET_KEY`
- `DIFY_DB_PASSWORD`
- `DIFY_INNER_API_KEY`
- `DIFY_PLUGIN_DAEMON_KEY`
- `DIFY_PRIVATE_AGENT_DSLS`
- `DIFY_PRIVATE_AGENT_DSL_TOKEN`
- `DIFY_PRIVATE_AGENT_MCP_PROVIDERS`
- `DIFY_PRIVATE_AGENT_TOOL_PROVIDERS`
- `DIFY_PRIVATE_PUBLISH_AGENT_MCP_APPS`
- `DIFY_PR_AUTOMATION_REPOS`
- `DIFY_REDIS_PASSWORD`
- `DIFY_SANDBOX_API_KEY`
- `DIFY_SECRET_KEY`
- `DIFY_VIKUNJA_CLERK_ALLOWED_PROJECTS`
- `DIFY_VIKUNJA_CLERK_DENIED_PROJECTS`
- `DIFY_VIKUNJA_CLERK_INBOX_PROJECT_ID`
- `DIFY_VIKUNJA_TRIAGE_ALLOWED_PROJECTS`
- `DIFY_VIKUNJA_TRIAGE_DENIED_PROJECTS`
- `DIFY_VIKUNJA_TRIAGE_RANK_ONLY_PROJECTS`
- `DIFY_VIKUNJA_TRIAGE_READONLY_PROJECTS`
- `DIFY_WEAVIATE_API_KEY`
- `N8N_DB_PASSWORD`
- `N8N_ENCRYPTION_KEY`
- `N8N_OWNER_EMAIL`
- `N8N_OWNER_PASSWORD`
- `OPENBAO_APPROLE_DIFY_AGENT_SECRET_ID_ISSUER_ROLE_ID`
- `OPENBAO_APPROLE_DIFY_AGENT_SECRET_ID_ISSUER_SECRET_ID`
- `OPENHANDS_VIKUNJA_TASK_REPO_ALLOWLIST`
- `PROXMOX_SSH_KEY_PATH`
- `PROXMOX_SUBDOMAIN`
- `SECRET_STORE_ADDR`
- `TOFU_INVENTORY_PATH`
- `TOFU_INVENTORY_S3_URI`
- `WORK_LOOP_SKIP_TOPICS`

## Validate

```sh
nix develop --command env PROXMOX_SUBDOMAIN=example.test TOFU_INVENTORY_PATH="$PWD/tests/fixtures/inventory.json" ansible-playbook tests/verify_inventory.yml
nix develop --command python3 -m pytest tests
nix develop --command pre-commit run --all-files
```
