import logging

from .main import cli

logger = logging.getLogger(__name__)
FORMAT = "[%(levelname)s %(asctime)s %(module)s.%(funcName)s:%(lineno)d] %(message)s"
logging.basicConfig(format=FORMAT, level=logging.INFO)
