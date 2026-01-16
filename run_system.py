#!/usr/bin/env python3
"""
Content Compliance Screening System - Main Runner
Masjid-Al-Haram Vicinity Book Compliance Checker

Usage:
    python run_system.py

This script runs the complete content compliance screening pipeline.
All inputs should be placed in the data/ folder.
All outputs will be saved to the output/ folder.
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from final_decision_engine import main

if __name__ == "__main__":
    print("🕌 Content Compliance Screening System")
    print("📍 Masjid-Al-Haram Vicinity Book Compliance")
    print("=" * 50)
    main()
