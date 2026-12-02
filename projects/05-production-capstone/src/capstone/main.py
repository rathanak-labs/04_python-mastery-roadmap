"""Local development entry point; use a production WSGI server in deployment."""

import os
from wsgiref.simple_server import make_server

from capstone.config import Settings
from capstone.http import create_app
from capstone.observability import configure_logging


def main() -> None:
    settings = Settings.from_mapping(os.environ)
    configure_logging(settings.log_level)
    application = create_app(settings)
    with make_server("127.0.0.1", 8000, application) as server:
        print("Development server listening at http://127.0.0.1:8000")
        server.serve_forever()


if __name__ == "__main__":
    main()
