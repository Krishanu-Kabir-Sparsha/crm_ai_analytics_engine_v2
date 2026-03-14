# -*- coding: utf-8 -*-
from . import models
from . import controllers
from . import services

def _pre_init_hook(env):
    """
    Hook to install necessary python packages before module starts
    """
    import subprocess
    import sys
    import logging

    _logger = logging.getLogger(__name__)

    # Required libraries for AI Analytics
    required_packages = [
        'scikit-learn',
        'pandas',
        'numpy',
        'matplotlib',
        'plotly',
        'statsmodels',
        'xgboost',
        'joblib'
    ]

    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            _logger.info(f"Installing missing python package: {package}")
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            except Exception as e:
                _logger.error(f"Failed to install package {package}. Error: {e}")
