"""The evaluation guest stays apart from production values, groups and playbooks."""

from pathlib import Path

import pytest
import yaml

from test_hatchet_deployment import _render

ROOT = Path(__file__).resolve().parents[1]
LOADER = ROOT / "inventory/load_tofu.yml"
PLAYBOOKS = ROOT / "playbooks"


def _load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_evaluation_secret_path_is_not_in_a_production_domain():
    sim = _load(ROOT / "inventory/group_vars/sim_eval_group.yml")
    values = _load(ROOT / "inventory/group_vars/all.yml")
    evaluation_path = sim["sim_docker_openbao_path"]
    domain_paths = [
        path if isinstance(path, str) else path["path"]
        for domain in values["automation_secret_domains"]
        for path in domain["paths"]
    ]

    assert evaluation_path == "ai/eval/specialist-platform/sim"
    assert all(
        evaluation_path != path and not evaluation_path.startswith(path + "/")
        for path in domain_paths
    )


GUARD_NAME = "Refuse an evaluation guest that also carries a production tag"
GUARD = next(
    task
    for play in _load(LOADER)
    for task in play["tasks"]
    if task.get("name") == GUARD_NAME
)


@pytest.mark.parametrize(
    ("tags", "accepted"),
    [
        pytest.param(["sim-eval", "dify"], False, id="eval-then-production"),
        pytest.param(["dify", "sim-eval"], False, id="production-then-eval"),
        pytest.param(["sim-eval"], True, id="evaluation-only"),
        pytest.param(["dify"], True, id="production-only"),
        pytest.param([], True, id="no-tags"),
    ],
)
def test_inventory_guard_accepts_only_nonconflicting_tag_sets(tags, accepted):
    expression = GUARD["ansible.builtin.assert"]["that"]
    variables = {
        "item": {"key": "fixture", "value": {"tags": tags}},
        "production_tags": GUARD["vars"]["production_tags"],
    }

    assert _render("{{ " + expression + " }}", variables) is accepted


def test_sim_eval_tag_maps_only_to_sim_eval_group():
    add = next(
        task
        for play in _load(LOADER)
        for task in play["tasks"]
        if task.get("name") == "Add the containers this repository works with"
    )
    groups = add["vars"]["inventory_resolve_container_groups"]

    assert groups["sim_eval_group"] == ["sim-eval"]
    assert {group for group, tags in groups.items() if "sim-eval" in tags} == {"sim_eval_group"}


def test_only_baseline_and_specialist_eval_name_sim_eval_group():
    naming = {path.name for path in PLAYBOOKS.rglob("*.yml") if "sim_eval_group" in path.read_text(encoding="utf-8")}

    assert naming == {"site.yml", "specialist-eval.yml"}


def test_specialist_eval_targets_only_localhost_and_sim_eval_group():
    plays = _load(PLAYBOOKS / "specialist-eval.yml")
    targets = [play["hosts"] for play in plays if "hosts" in play]

    assert set(targets) == {"localhost", "sim_eval_group"}
    assert len(targets) == 2


def test_specialist_eval_requires_openbao_endpoint_resolution():
    plays = _load(PLAYBOOKS / "specialist-eval.yml")
    endpoint = next(
        task
        for play in plays
        for task in play.get("tasks", [])
        if task.get("ansible.builtin.include_role", {}).get("name")
        == "dryvist.homelab.openbao_secrets"
    )

    assert endpoint["vars"]["openbao_secrets_fail_when_unavailable"] is True
