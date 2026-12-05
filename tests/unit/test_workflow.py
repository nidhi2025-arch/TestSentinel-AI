from app.agents.workflow import AGENT_NAMES, run_workflow


def test_workflow_runs_exactly_seven_bounded_agents():
    events = []
    state = run_workflow(
        "Transfers require active accounts and idempotency.",
        event_sink=lambda agent, status, details: events.append((agent, status, details)),
    )
    assert state["agent_trace"] == AGENT_NAMES
    assert [event[0] for event in events] == AGENT_NAMES
    assert state["artifact"]["execution"] == "disabled_until_isolated_runner_verified"
