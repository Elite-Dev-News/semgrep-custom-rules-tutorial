import logging

logger = logging.getLogger(__name__)


def report(count):
    # ruleid: no-print
    logger.info(f"imported {count} links")
    # ruleid: no-print
    logger.info("done")
    # ok: no-print
    logger.info("imported %d links", count)
