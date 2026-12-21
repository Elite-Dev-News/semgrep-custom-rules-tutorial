import logging

logger = logging.getLogger(__name__)


def report(count):
    # ruleid: no-print
    print(f"imported {count} links")
    # ruleid: no-print
    print("done")
    # ok: no-print
    logger.info("imported %d links", count)
