from fastapi.testclient import TestClient

from server.app import app
from server.env import JiraToCodeEnv


def test_websocket_episode_keeps_selected_task_and_id(monkeypatch):
    monkeypatch.setenv("JIRA_TASK_LEVEL", "medium")
    with TestClient(app) as client, client.websocket_connect("/ws") as session:
        session.send_json({
            "type": "reset",
            "data": {"task_id": "easy_4", "episode_id": "pagination-run", "seed": 42},
        })
        reset = session.receive_json()
        assert reset["data"]["observation"]["jira_ticket"] == JiraToCodeEnv.TASKS["easy_4"]["ticket"]

        session.send_json({"type": "state"})
        initial_state = session.receive_json()["data"]
        assert initial_state["episode_id"] == "pagination-run"
        assert initial_state["step_count"] == 0

        session.send_json({"type": "step", "data": {"action_type": "list_files"}})
        step = session.receive_json()
        assert step["type"] == "observation", step
        assert "pagination.py" in step["data"]["observation"]["file_tree"]
        assert step["data"]["reward"] == 0.02
        assert step["data"]["done"] is False

        session.send_json({"type": "state"})
        state = session.receive_json()["data"]
        assert state["episode_id"] == initial_state["episode_id"]
        assert state["step_count"] == 1


def test_reset_rejects_unknown_task_over_http():
    with TestClient(app) as client:
        response = client.post("/reset", json={"task_id": "does-not-exist"})

    assert response.status_code == 422
    assert "Unknown Jira task" in response.json()["detail"]


def test_reset_assigns_a_fresh_default_episode_id():
    env = JiraToCodeEnv()
    try:
        env.reset()
        first_id = env.state().episode_id
        env.reset()

        assert first_id
        assert env.state().episode_id
        assert env.state().episode_id != first_id
    finally:
        env.close()
