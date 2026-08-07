"""
AI Health Screening System — pytest Configuration
========================================
Ensures the backend package is discoverable during test runs.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

