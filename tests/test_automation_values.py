"""Order, isolation and group contracts for our plays and the inventory loader.

These cases read the committed YAML only, so they hold without the collections
installed.
"""

from pathlib import Path
import re

import pytest
import yaml
from ansible.errors import AnsibleError
from test_hatchet_deployment import _render

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "playbooks/site.yml"
KILLTEST = ROOT / "playbooks/hatchet-killtest.yml"
SPECIALIST_EVAL = ROOT / "playbooks/specialist-eval.yml"
LOADER = ROOT / "inventory/load_tofu.yml"
SECRETS_PLAY = "Read the private values of our services"
GATE_PLAY = "Fail the run if any isolated play recorded a failure"
RESCUE_TASKS = "tasks/record_isolated_failure.yml"
# The services whose plays must survive one another's failures.
ISOLATED_SERVICES = {
    "crawl4ai_docker",
    "dify_docker",
    "hatchet_docker",
    "langgraph_docker",
    "langflow_docker",
    "n8n_docker",
    "searxng_docker",
    "vpn_exit_docker",
}
# Ansible already knows these; the loader never has to add them.
IMPLICIT_GROUPS = {"all", "localhost", "ungrouped"}


def _load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _tasks(node):
    """Every task, descending into block, rescue and always."""
    for task in node or []:
        yield task
        for key in ("block", "rescue", "always"):
            yield from _tasks(task.get(key))


def _tags(play):
    tags = play.get("tags", [])
    return [tags] if isinstance(tags, str) else list(tags)


def _hosts(play):
    hosts = play.get("hosts", [])
    entries = hosts if isinstance(hosts, list) else [hosts]
    named = {group for entry in entries for group in str(entry).split(":") if not group.startswith("!")}
    return named - IMPLICIT_GROUPS - {""}


def _converges_a_role(play):
    """Every service is converged by including a role, so those plays need the secrets."""
    return any(
        key.endswith(("include_role", "import_role"))
        for task in _tasks(play.get("tasks"))
        for key in task
    )


def test_the_secrets_play_precedes_every_role_play_and_covers_their_hosts():
    plays = _load(SITE)
    secrets_at = next(i for i, play in enumerate(plays) if play["name"] == SECRETS_PLAY)
    converging_at = [i for i, play in enumerate(plays) if _converges_a_role(play)]
    assert converging_at
    assert secrets_at < min(converging_at)

    secrets = plays[secrets_at]
    assert "always" in _tags(secrets), "a tagged run would converge a service without its secrets"
    assert secrets["tasks"][0]["when"] == (
        "ansible_run_tags | difference(['baseline']) | length > 0"
    )
    needs = set()
    for play in (plays[i] for i in converging_at):
        needs |= _hosts(play)
    assert needs <= _hosts(secrets)


def test_each_service_play_is_isolated_and_the_last_play_reports_the_recorded_names():
    plays = _load(SITE)
    recorded = set()
    for play in (play for play in plays if _converges_a_role(play)):
        guarded = [task for task in play["tasks"] if "rescue" in task]
        assert len(guarded) == 1, play["name"]
        rescue = guarded[0]["rescue"]
        assert len(rescue) == 1, play["name"]
        include = rescue[0]["ansible.builtin.include_tasks"]
        assert (include["file"] if isinstance(include, dict) else include) == RESCUE_TASKS, play["name"]
        recorded.add(rescue[0]["vars"]["_isolated_play_name"])

    assert recorded == ISOLATED_SERVICES
    assert plays[-1]["name"] == GATE_PLAY
    assert "always" in _tags(plays[-1]), "the gate must run even under --tags"


def test_the_loader_adds_a_group_for_every_group_a_play_names():
    loader = _load(LOADER)
    added = next(
        task for task in loader[0]["tasks"] if task["name"] == "Add the containers this repository works with"
    )
    groups = set(added["vars"]["inventory_resolve_container_groups"])

    named = set()
    for path in (SITE, KILLTEST, SPECIALIST_EVAL):
        for play in _load(path):
            named |= _hosts(play)
        # A play also reaches a group without naming it in hosts, as the kill test
        # does when it picks an ingress host to probe from.
        named |= set(re.findall(r"groups\[\s*'([^']+)'\s*\]", path.read_text(encoding="utf-8")))

    named -= IMPLICIT_GROUPS
    assert named
    assert named <= groups


def test_the_login_header_never_follows_a_redirect():
    requests = [
        task["ansible.builtin.uri"]
        for task in _tasks(_load(ROOT / "playbooks/tasks/automation_secrets.yml"))
        if "ansible.builtin.uri" in task
    ]
    assert requests
    for request in requests:
        assert request["follow_redirects"] == "none"
        assert set(request["headers"]) == set(request["unredirected_headers"])


@pytest.mark.parametrize(
    "hosts, tags, skip, selected",
    [
        (["vpn-exit-a"], ["all"], [], True),
        (["n8n-a", "vpn-exit-a"], ["vpn_exit_docker"], [], True),
        (["n8n-a"], ["all"], [], False),
        (["vpn-exit-a"], ["n8n_docker"], [], False),
        (["vpn-exit-a"], ["all"], ["vpn_exit_docker"], False),
    ],
)
def test_vpn_login_is_read_only_for_a_selected_exit(hosts, tags, skip, selected):
    play = next(play for play in _load(SITE) if play["name"] == SECRETS_PLAY)
    scope = {
        **play["vars"],
        "ansible_play_hosts_all": hosts,
        "groups": {"vpn_exit_group": ["vpn-exit-a"]},
        "ansible_run_tags": tags,
        "ansible_skip_tags": skip,
    }
    assert _render(play["vars"]["automation_vpn_exit_selected"], scope) is selected


def test_vpn_exit_uses_one_required_login_in_its_own_domain():
    values = _load(ROOT / "inventory/group_vars/all.yml")
    assert values["automation_vpn_exit_domain"] == {
        "name": "vpn-exit",
        "credential_domain": "local-llm",
        "paths": [{"zone": "ext-ai", "service": "proton-vpn", "instance": "web-search", "access": "rw"}],
    }
    bindings = _load(ROOT / "inventory/group_vars/vpn_exit_group.yml")
    for option, field in {
        "private_key": "PROTON_WG_IFACE_PRIVATE_KEY",
        "address": "PROTON_WG_IFACE_ADDRESS",
        "peer_public_key": "PROTON_WG_PEER_PUBLIC_KEY",
        "peer_endpoint": "PROTON_WG_PEER_ENDPOINT",
    }.items():
        expression = bindings[f"vpn_exit_docker_{option}"]
        assert f"bao_vpn_exit_secrets.{field}" in expression
        with pytest.raises(AnsibleError, match="OpenBao fetch did not supply it"):
            _render(expression, {"bao_vpn_exit_secrets": {field: ""}})


def test_only_the_exit_gets_the_proxy_password_and_requires_it():
    bindings = _load(ROOT / "inventory/group_vars/vpn_exit_group.yml")
    apps = {"crawl4ai_api_token": "fixture", "vpn_exit_proxy_password": "sample"}
    domains = {"apps": apps}
    shared = next(t["ansible.builtin.set_fact"]["bao_apps_secrets"]
                  for t in _load(ROOT / "playbooks/tasks/automation_secrets.yml")
                  if "bao_apps_secrets" in t.get("ansible.builtin.set_fact", {}))
    assert _render(shared, {"automation_secrets_read": domains}) == {"crawl4ai_api_token": "fixture"}
    scope = {"hostvars": {"localhost": {"openbao_secrets_by_domain": domains}}}
    password = bindings["vpn_exit_docker_proxy_password"]
    assert _render(password, scope) == apps["vpn_exit_proxy_password"]
    apps["vpn_exit_proxy_password"] = ""
    with pytest.raises(AnsibleError, match="OpenBao fetch did not supply it"):
        _render(password, scope)


def test_n8n_owner_password_comes_from_openbao_alone(monkeypatch):
    monkeypatch.setenv("N8N_OWNER_PASSWORD", "from-the-environment")
    password = _load(ROOT / "inventory/group_vars/n8n_group.yml")["n8n_owner_password"]
    assert _render(password, {"bao_apps_secrets": {"n8n_owner_password": "sample"}}) == "sample"
    with pytest.raises(AnsibleError, match="OpenBao fetch did not supply it"):
        _render(password, {"bao_apps_secrets": {"n8n_owner_password": ""}})


def test_n8n_sends_only_public_calls_through_the_exit():
    values = _load(ROOT / "inventory/group_vars/n8n_group.yml")
    secrets = {"apps": {"vpn_exit_proxy_password": "a/b@c"}}
    scope = {"groups": {"vpn_exit_group": ["exit"]}, "ingress_domain": "public.test", "hostvars": {
        "exit": {"vpn_exit_docker_proxy_user": "user"},
        "localhost": {"openbao_secrets_by_domain": secrets, "tofu_data": {"domain": "internal.test"}}}}
    assert _render(values["n8n_proxy_url"], scope) == "http://user:a%2Fb%40c@exit.internal.test:8888"
    direct = _render(values["n8n_no_proxy"], scope).split(",")
    assert {".internal.test", ".public.test", "slack.com", ".slack.com"} <= set(direct)


def test_vpn_exit_checks_the_proxy_before_the_direct_address_on_the_exit_only():
    play = next(play for play in _load(SITE) if "vpn_exit_docker" in _tags(play))
    assert play["hosts"] == "vpn_exit_group"
    gather, deploy, check = play["tasks"][0]["block"]
    assert gather["ansible.builtin.include_tasks"] == "tasks/gather.yml"
    assert deploy["ansible.builtin.include_role"]["name"] == "jacobpevans.ai_apps.vpn_exit_docker"
    assert check["no_log"] is True and check["when"] == "not ansible_check_mode"
    proxy, direct, verify = check["block"]
    assert "community.general.ipify_facts" in proxy and "community.general.ipify_facts" in direct
    user = _load(ROOT / "inventory/group_vars/vpn_exit_group.yml")["vpn_exit_docker_proxy_user"]
    scope = dict(vpn_exit_docker_proxy_user=user, vpn_exit_docker_proxy_password="fixture",
                 vpn_exit_docker_proxy_port=8081)
    assert {key: _render(value, scope) for key, value in proxy["environment"].items()} == {
        "https_proxy": f"http://{user}:fixture@localhost:8081", "no_proxy": "", "NO_PROXY": ""
    }
    assert direct["environment"]["no_proxy"] == "*"
    fact = "ansible_facts.ipify_public_ip"
    assert f"{proxy['register']}.{fact} != {direct['register']}.{fact}" in verify["ansible.builtin.assert"]["that"]


def test_a_module_on_the_runner_runs_without_sudo():
    """The guests' `ansible_become` variable overrides a task's `become`, and the runner has no sudo."""
    requests = [
        task
        for task in _tasks(_load(ROOT / "playbooks/tasks/automation_secrets.yml"))
        if task.get("delegate_to") == "localhost" and "ansible.builtin.set_fact" not in task
    ]
    assert requests
    assert all(task["vars"]["ansible_become"] is False for task in requests)


def test_the_dify_agent_import_tag_stands_on_steps_only():
    """The role's tasks inherit the tags of the play and the block, so a tag there would run the whole role."""
    play = next(play for play in _load(SITE) if play.get("hosts") == "dify_group" and "dify_docker" in _tags(play))
    (block,) = play["tasks"]
    assert "dify_agent_import" not in _tags(play) + _tags(block)
    steps = block["block"] + block["rescue"]
    assert all(step["tags"] == ["dify_agent_import"] for step in steps)
    includes = [step["ansible.builtin.include_tasks"] for step in steps if "ansible.builtin.include_tasks" in step]
    assert all(include["apply"]["tags"] == ["dify_agent_import"] for include in includes)
    (role,) = [step["ansible.builtin.include_role"] for step in steps if "ansible.builtin.include_role" in step]
    assert "apply" not in role


def test_the_guest_values_reach_every_group_of_the_loader():
    loader = _load(LOADER)
    added = next(
        task for task in loader[0]["tasks"] if task["name"] == "Add the containers this repository works with"
    )
    hosts = _load(ROOT / "inventory/hosts.yml")
    assert set(hosts["all"]["children"]["service_guests"]["children"]) == set(
        added["vars"]["inventory_resolve_container_groups"]
    ) - {"specialist_eval_group"}


def test_the_baseline_names_exactly_the_deployed_groups():
    (play,) = [p for p in _load(SITE) if p.get("ansible.builtin.import_playbook") == "jacobpevans.platform.baseline"]
    assert _hosts({"hosts": play["vars"]["baseline_hosts"]}) == {
        "crawl4ai_group",
        "dify_group",
        "docker_ai_group",
        "langflow_group",
        "langgraph_group",
        "n8n_group",
        "searxng_group",
        "specialist_eval_group",
        "vpn_exit_group",
    }


def test_new_site_plays_use_the_collection_roles_and_existing_tags():
    expected = {
        "langflow_group": ("langflow_docker", "jacobpevans.ai_apps.langflow_docker"),
    }
    plays = _load(SITE)
    for group, (tag, role_name) in expected.items():
        play = next(play for play in plays if play.get("hosts") == group)
        assert _tags(play) == [tag, "ai-orchestration"]
        (block,) = play["tasks"]
        gather, deploy = block["block"]
        assert gather["ansible.builtin.include_tasks"] == "tasks/gather.yml"
        assert deploy["ansible.builtin.include_role"]["name"] == role_name
        assert block["rescue"][0]["ansible.builtin.include_tasks"] == RESCUE_TASKS


def test_langflow_router_key_is_bound_to_the_apps_domain():
    values = _load(ROOT / "inventory/group_vars/all.yml")
    apps = next(domain for domain in values["automation_secret_domains"] if domain["name"] == "apps")
    assert {"path": "apps/langflow", "optional": True} in apps["paths"]
    group_values = _load(ROOT / "inventory/group_vars/langflow_group.yml")
    assert "bao_apps_secrets.langflow_llm_router_key" in group_values["langflow_docker_llm_api_key"]


def test_sim_evaluation_stays_standalone_and_reads_no_secret_domain():
    site = _load(SITE)
    assert all(
        play.get("ansible.builtin.import_playbook") != "specialist-eval.yml"
        for play in site
    )
    plays = _load(SPECIALIST_EVAL)
    assert plays[0]["ansible.builtin.import_playbook"] == "../inventory/load_tofu.yml"
    endpoint_play = plays[1]
    endpoint = endpoint_play["tasks"][0]
    assert endpoint["ansible.builtin.include_role"]["name"] == "dryvist.homelab.openbao_secrets"
    assert endpoint["vars"]["openbao_secrets_domains"] == []
    sim_play = next(play for play in plays if play.get("hosts") == "sim_eval_group")
    assert _tags(sim_play) == ["sim_docker", "specialist-eval"]
    gather, deploy = sim_play["tasks"]
    assert gather["ansible.builtin.include_tasks"] == "tasks/gather.yml"
    assert deploy["ansible.builtin.include_role"]["name"] == "jacobpevans.ai_apps.sim_docker"
    # Only site.yml ends with the gate play, so a rescue here would turn a failed run green.
    assert not any("rescue" in task for task in sim_play["tasks"])


def test_the_evaluation_guard_knows_every_production_tag_of_the_loader():
    (play,) = _load(LOADER)
    tasks = {task["name"]: task for task in play["tasks"]}
    guard = tasks["Refuse an evaluation guest that also carries a production tag"]
    added = tasks["Add the containers this repository works with"]
    assert play["tasks"].index(guard) < play["tasks"].index(added)
    mapped = {tag for tags in added["vars"]["inventory_resolve_container_groups"].values() for tag in tags}
    assert set(guard["vars"]["production_tags"]) == {tag for tag in mapped if not tag.endswith("-eval")}
