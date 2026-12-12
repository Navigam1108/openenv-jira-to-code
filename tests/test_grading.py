import pytest

from jira_to_code.models import JiraCodeAction
from server.env import JiraToCodeEnv


@pytest.mark.parametrize(
    ("action_type", "expected_reward", "expected_done"),
    [("run_tests", 0.07, False), ("submit", 0.27, True)],
)
def test_partial_credit_uses_pytest_outcomes(
    tmp_path, action_type, expected_reward, expected_done
):
    (tmp_path / "test_example.py").write_text(
        "def test_success():\n"
        "    assert True\n\n"
        "def test_failed_calculation():\n"
        "    assert 2 * 3 == 5, 'Only 0 passed the threshold'\n",
        encoding="utf-8",
    )
    env = JiraToCodeEnv()
    env.workspace_dir = str(tmp_path)

    observation, reward, done, _ = env.step(JiraCodeAction(action_type=action_type))

    assert observation.error is None
    assert "1 failed, 1 passed" in observation.test_output
    assert reward == pytest.approx(expected_reward)
    assert done is expected_done


def test_skipped_suite_does_not_earn_full_credit(tmp_path):
    (tmp_path / "test_example.py").write_text(
        "import pytest\n\n"
        "@pytest.mark.skip(reason='Optional dependency unavailable')\n"
        "def test_example():\n"
        "    pass\n",
        encoding="utf-8",
    )
    env = JiraToCodeEnv()
    env.workspace_dir = str(tmp_path)

    observation, reward, done, _ = env.step(JiraCodeAction(action_type="submit"))

    assert observation.error is None
    assert "1 skipped" in observation.test_output
    assert reward == pytest.approx(0.02)
    assert done


def test_async_pytest_task_is_graded(tmp_path):
    (tmp_path / "test_example.py").write_text(
        "import pytest\n\n"
        "@pytest.mark.asyncio\n"
        "async def test_example():\n"
        "    assert True\n",
        encoding="utf-8",
    )
    env = JiraToCodeEnv()
    env.workspace_dir = str(tmp_path)

    observation, reward, done, _ = env.step(JiraCodeAction(action_type="submit"))

    assert observation.error is None
    assert "1 passed" in observation.test_output
    assert reward == 0.99
    assert done
