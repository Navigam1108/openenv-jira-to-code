from pathlib import Path

import pytest

from jira_to_code.models import JiraCodeAction
from server.env import JiraToCodeEnv


@pytest.mark.parametrize("task_id", JiraToCodeEnv.TASKS)
def test_reset_loads_task_outside_checkout(monkeypatch, tmp_path, task_id):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("JIRA_TASK_LEVEL", task_id)
    env = JiraToCodeEnv()

    try:
        observation = env.reset()
        assert observation.jira_ticket == JiraToCodeEnv.TASKS[task_id]["ticket"]
        assert any(Path(name).name.startswith("test_") for name in observation.file_tree)
        source = next(
            name for name in observation.file_tree
            if name.endswith(".py") and not Path(name).name.startswith("test_")
        )
        action = JiraCodeAction(action_type="read_file", file_path=source)
        result, _, _, _ = env.step(action)
        assert result.current_file_content
        assert result.error is None
    finally:
        env.close()
