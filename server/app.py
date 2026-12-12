import os

import uvicorn
from fastapi import Request
from fastapi.responses import JSONResponse
from openenv.core.env_server import Environment, State, create_web_interface_app

from jira_to_code.models import JiraCodeAction, JiraCodeObservation
from server.env import JiraToCodeEnv, UnknownTaskError


class JiraToCodeServerEnv(Environment[JiraCodeAction, JiraCodeObservation, State]):
    """Expose observations to OpenEnv while preserving the local step tuple."""

    def __init__(self) -> None:
        super().__init__()
        self._benchmark = JiraToCodeEnv()

    def reset(
        self,
        seed: int | None = None,
        episode_id: str | None = None,
        *,
        task_id: str | None = None,
    ) -> JiraCodeObservation:
        return self._benchmark.reset(seed=seed, episode_id=episode_id, task_id=task_id)

    def step(self, action: JiraCodeAction) -> JiraCodeObservation:
        observation, _, _, _ = self._benchmark.step(action)
        return observation

    @property
    def state(self) -> State:
        return self._benchmark.state()

    def close(self) -> None:
        self._benchmark.close()


app = create_web_interface_app(JiraToCodeServerEnv, JiraCodeAction, JiraCodeObservation)


@app.exception_handler(UnknownTaskError)
async def unknown_task(_request: Request, error: UnknownTaskError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(error)})


@app.get("/")
def root():
    return {"message": "Jira-to-Code running"}


@app.get("/health")
def health():
    return {"status": "ok"}


def main():
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run("server.app:app", host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
