import uvicorn

from src.infrastructure.config.settings import app_configs
from src.setup.fastapi_setup import create_fastapi_app

app = create_fastapi_app()


def main() -> None:
    uvicorn.run(
        "src.run:app",
        host=app_configs.app.app_host,
        port=app_configs.app.app_port,
    )


if __name__ == "__main__":
    main()
