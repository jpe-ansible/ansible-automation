"""The Dify role reads the model registry, so its play fetches it first."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _load(path):
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def test_dify_gets_the_model_registry_before_its_role_runs():
    play = next(play for play in _load("playbooks/site.yml") if play.get("hosts") == "dify_group")
    names = [step["name"] for step in play["tasks"][0]["block"]]
    assert names.index("Get the model registry") < names.index("Include dify_docker role")

    registry_dir = _load("inventory/group_vars/dify_group.yml")["llm_router_registry_dir"]
    checkout = _load("playbooks/tasks/checkout_model_registry.yml")[0]
    assert registry_dir.endswith("/ansible-llm/llm-models.d")
    assert checkout["ansible.builtin.git"]["dest"] == "{{ llm_router_registry_dir | dirname }}"
