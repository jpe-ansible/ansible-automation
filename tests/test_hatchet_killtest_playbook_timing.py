"""Kill test A safety contracts: worst-case timing, restore reconcile and the recovery reserve."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PLAYBOOK = ROOT / "playbooks/hatchet-killtest.yml"
TASKS = ROOT / "playbooks/tasks"


def _load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_restore_reconciles_from_upid_and_readiness_inside_always():
    phases = _load(TASKS / "hatchet_killtest_phases.yml")[0]
    restore = phases["always"][0]
    reconcile = next(t for t in restore["block"] if t["name"].startswith("Reconcile start"))
    assert "hatchet_killtest_deadline_epoch" in str(reconcile["when"])
    assert "hatchet_killtest_back.status" in str(reconcile["when"])
    start_tasks = _load(TASKS / "hatchet_killtest_start.yml")
    post = next(t for t in start_tasks if t["name"].startswith("Send start"))
    poll = next(t for t in start_tasks if "until" in t)
    probe = next(t for t in start_tasks if t["name"].startswith("Probe the target"))
    assert "hatchet_killtest_upids" in str(post["when"])
    assert "hatchet_killtest_deadline_epoch" in str(poll["until"])
    assert "hatchet_killtest_deadline_epoch" in str(poll["when"])
    assert "stopped" in poll["until"]
    assert probe["ansible.builtin.uri"]["timeout"] == 3
    assert "hatchet_killtest_deadline_epoch" in str(probe["when"])
    assert any("already running" in str(t) for t in start_tasks)
    assert any(t["name"].startswith("Require the target confirmed running and ready")
               for t in restore["block"])
    assert restore["rescue"][-1]["ansible.builtin.fail"]


def test_kill_and_survivor_work_stops_before_the_recovery_reserve():
    phases = _load(TASKS / "hatchet_killtest_phases.yml")[0]
    assert "hatchet_killtest_recovery_reserve" in str(phases["block"][0]["ansible.builtin.assert"])
    down = next(t for t in phases["block"] if t["name"].startswith("Probe the target until"))
    assert "hatchet_killtest_recovery_reserve" in str(down["until"])
    ready = _load(TASKS / "hatchet_killtest_ready.yml")
    loop = next(t for t in ready if "loop" in t)
    assert "hatchet_killtest_recovery_reserve" in str(loop["when"])
