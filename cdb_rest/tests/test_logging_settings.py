import os
import runpy
import unittest
from pathlib import Path
from unittest.mock import patch


SETTINGS_PATH = Path(__file__).parents[2] / 'nopayloaddb' / 'settings.py'


class LoggingSettingsTests(unittest.TestCase):
    def test_file_mode_selects_file_handler(self):
        with patch.dict(os.environ, {'DJANGO_LOGGING': 'file', 'DJANGO_LOGPATH': '/tmp'}):
            logging = runpy.run_path(str(SETTINGS_PATH))['LOGGING']

        self.assertIn('file', logging['handlers'])
        self.assertEqual(logging['loggers']['django']['handlers'], ['file'])

    def test_default_mode_selects_console_handler(self):
        with patch.dict(os.environ, {'DJANGO_LOGGING': ''}):
            logging = runpy.run_path(str(SETTINGS_PATH))['LOGGING']

        self.assertEqual(logging['loggers']['django']['handlers'], ['console'])
        self.assertEqual(logging['root']['handlers'], ['console'])
