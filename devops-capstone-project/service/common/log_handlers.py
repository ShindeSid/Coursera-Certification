"""
Logging setup: reuse the gunicorn log handlers when the service runs under gunicorn
"""
import logging


def init_logging(app, logger_name):
    """Send the Flask app logs to the handlers of the named logger, if it has any"""
    source = logging.getLogger(logger_name)
    if source.handlers:
        app.logger.handlers = source.handlers
        app.logger.setLevel(source.level)
        app.logger.propagate = False
        app.logger.info("Logging handler established")
