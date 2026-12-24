"""Inventory, database and shared-secret contracts for the Hatchet Docker AI pair.

Expressions render through Ansible's Templar, the engine the loader and the
role use, so these cases test the committed text rather than a copy of it.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

ROOT = Path(__file__).resolve().parents[1]
LOADER = ROOT / "inventory/load_tofu.yml"
GROUP_VARS = ROOT / "inventory/group_vars/docker_ai_group.yml"
PLAYS = "playbooks/site.yml"


def _render(source, variables):
    templar = Templar(loader=DataLoader())
    templar.available_variables = variables
    return templar.template(trust_as_template(source))


def _container_groups():
    plays = yaml.safe_load(LOADER.read_text(encoding="utf-8"))
    add = next(task for task in plays[0]["tasks"] if task["name"] == "Add the containers this repository works with")
    return add["vars"]["inventory_resolve_container_groups"]


def test_docker_ai_tag_maps_to_group_and_legacy_group_is_gone():
    assert _container_groups()["docker_ai_group"] == ["docker-ai"]
    assert (ROOT / "inventory/group_vars/docker_ai_group.yml").is_file()

    legacy_group = "_".join(("hatchet", "group"))
    assert not (ROOT / "inventory/group_vars" / f"{legacy_group}.yml").exists()
    result = subprocess.run(
        ["git", "grep", "-n", legacy_group],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1, result.stdout + result.stderr


def test_docker_ai_pair_tags_land_in_docker_ai_group():
    assert _container_groups()["docker_ai_group"] == ["docker-ai"]


def test_db_host_is_the_writable_apps_primary():
    source = yaml.safe_load(GROUP_VARS.read_text(encoding="utf-8"))["hatchet_docker_db_host"]
    variables = {
        "postgres_apps_primary_host": "apps-primary",
        "postgres_primary_host": "wrong-host",
        "hostvars": {"localhost": {"tofu_data": {"domain": "example.test"}}},
    }
    assert _render(source, variables).strip() == "apps-primary.example.test"


def _cookie_secrets(stored):
    source = yaml.safe_load(GROUP_VARS.read_text(encoding="utf-8"))["hatchet_docker_server_auth_cookie_secrets"]
    return _render(source, {"bao_apps_secrets": {"hatchet_server_auth_cookie_secrets": stored}}).strip()


def test_cookie_secret_renders_as_two_space_separated_16_char_keys():
    stored = "A" * 16 + "b" * 16

    parts = _cookie_secrets(stored).split(" ")

    assert parts == ["A" * 16, "b" * 16]


def test_cookie_secret_of_the_wrong_length_fails_the_render():
    import pytest
    from ansible.errors import AnsibleError

    with pytest.raises(AnsibleError, match="must be 32 characters"):
        _cookie_secrets("A" * 64)


def test_a_run_started_by_hand_is_opt_in_and_dry_by_default():
    plays = yaml.safe_load((ROOT / PLAYS).read_text(encoding="utf-8"))
    play = next(play for play in plays if "hatchet_fanout_run" in play.get("tags", []))
    assert "never" in play["tags"]
    assert play["vars"]["hatchet_fanout_run_input"] == {"dry_run": True}
