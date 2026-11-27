import pathlib
from collections.abc import Sequence

import turboenv

ENV = turboenv.TurboEnv()

ENV.load_envs(".env")

ENV.conditional("BASE_URL").depends_on(["DEEPSEEK_API_KEY", "OPEN_API_KEY"])

BASE_DIR: pathlib.Path = pathlib.Path(__file__).parent.absolute()

WORKSPACE = BASE_DIR / "workspace"

SKILLS_DIR: Sequence[pathlib.Path] = (BASE_DIR / ".agents",)

BASE_URL = ENV.url("BASE_URL", secured=True)

API_KEY = ENV.string("DEEPSEEK_API_KEY")

SYSTEM_PROMPT: str = """"""
