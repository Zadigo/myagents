import logging

LOGGER = logging.getLogger("baseagent")

logging.basicConfig(
    format="%(asctime)s %(levelname)s: %(message)s",
    level=logging.INFO,
    handlers=[logging.StreamHandler(), logging.FileHandler("log.txt")],
)
