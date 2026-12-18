import logging
import signal

from app import config
from app.core import database
from app.core.server import create_server
from app.routes import build_router

log = logging.getLogger("main")


def _stop(signum, frame):
    # docker stop gửi SIGTERM; đổi thành SystemExit để khối finally bên dưới dọn dẹp
    raise SystemExit(0)


def main() -> None:
    logging.basicConfig(
        level=logging.DEBUG
            if config.DEBUG
            else logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    signal.signal(signal.SIGTERM, _stop)

    # Prepare Datatbase
    database.init_pool()
    database.migrate()
    if config.SEED_DATA:
        database.seed_if_empty()

    # Buil Router
    server = create_server(build_router())

    # Build Server
    log.info("Server at http://%s:%s", config.HOST, config.PORT)
    try:
        server.serve_forever()
    except (KeyboardInterrupt, SystemExit):
        log.info("server shut down...")
    finally:
        server.server_close()
        database.close_pool()


if __name__ == "__main__":
    main()
