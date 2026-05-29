import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s - %(filename)s encountered error in %(funcName)s at %(lineno)d: %(message)s"
)

logger = logging.getLogger(__name__)

