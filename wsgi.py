import sys
import os
import logging
logging.basicConfig(stream=sys.stderr)
project_home = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_home)
from portfolio_lib.app import app as application

if __name__ == "__main__":
    app = application