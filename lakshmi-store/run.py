#!/usr/bin/env python3
"""
LAKSHMI STORE - Main Application Launcher
Runs the multi-threaded HTTP server and REST API for Lakshmi Store.
"""
import sys
import os
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(root_dir))

from backend.server import run_server
from backend.config import PORT, HOST

if __name__ == '__main__':
    run_server(port=PORT, host=HOST)
