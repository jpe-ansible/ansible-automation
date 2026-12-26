"""Order, isolation and group contracts for our plays and the inventory loader.

These cases read the committed YAML only, so they hold without the collections
installed.
"""

from pathlib import Path
import re

import yaml

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "playbooks/site.yml"
KILLTEST = ROOT / "playbooks/hatchet-killtest.yml"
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
    "n8n_docker",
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
    for path in (SITE, KILLTEST):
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
    )


def test_each_news_feed_posts_to_the_same_slack_channel_every_five_minutes():
    values = _load(ROOT / "inventory/group_vars/n8n_group.yml")
    (workflow,) = values["n8n_docker_workflows"]
    (bot,) = values["n8n_docker_credentials"]
    *feeds, post = workflow["nodes"]
    assert [feed["parameters"]["feedUrl"] for feed in feeds] == [
        "https://whenaireset.com/feed.xml", "https://openai.com/news/rss.xml", "https://status.claude.com/history.rss"
    ]
    for feed in feeds:
        assert feed["type"] == "n8n-nodes-base.rssFeedReadTrigger"
        assert feed["parameters"]["pollTimes"] == {"item": [{"mode": "everyX", "unit": "minutes", "value": 5}]}
        assert workflow["connections"][feed["name"]] == {"main": [[{"node": post["name"], "type": "main", "index": 0}]]}
    assert post["type"] == "n8n-nodes-base.slack"
    assert bot["type"] == "slackApi" and post["credentials"]["slackApi"]["id"] == bot["id"]
    params = post["parameters"]
    assert params["channelId"]["value"].startswith("{{ bao_apps_secrets.n8n_feeds_channel |")
    assert params["text"] == "{% raw %}={{ $prevNode.name }}\n{{ $json.title }}\n{{ $json.link }}{% endraw %}"
    assert params["otherOptions"] == {"includeLinkToWorkflow": False, "unfurl_links": False, "unfurl_media": False}
