"""Reproduce a calculator episode using only the installed benchmark."""

from jira_to_code.models import JiraCodeAction
from server.env import JiraToCodeEnv


def main() -> None:
    env = JiraToCodeEnv()
    try:
        initial = env.reset(task_id="easy", episode_id="calculator-demo")
        before, starter_reward, _, _ = env.step(JiraCodeAction(action_type="run_tests"))
        edit, _, _, _ = env.step(
            JiraCodeAction(
                action_type="write_file",
                file_path="calculator.py",
                content="def add(a, b):\n    return a + b\n",
            )
        )
        after, final_reward, done, _ = env.step(JiraCodeAction(action_type="submit"))

        print(initial.jira_ticket)
        print(f"Starter reward {starter_reward:.2f}")
        print(f"Submission reward {final_reward:.2f}")
        state = env.state()
        print(f"Completed {state.episode_id} in {state.step_count} steps")
        error = before.error or edit.error or after.error
        if error:
            raise SystemExit(error)
        if starter_reward >= final_reward or final_reward != 0.99 or not done:
            raise SystemExit(after.test_output or "The episode did not finish with full credit.")
    finally:
        env.close()


if __name__ == "__main__":
    main()
