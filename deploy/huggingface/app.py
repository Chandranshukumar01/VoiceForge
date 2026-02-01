import streamlit as st
import os
import sys

# Add backend to path so imports work
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_path = os.path.join(current_dir, "backend")
sys.path.append(backend_path)

# Import the actual main app
from frontend.streamlit_app import main

if __name__ == "__main__":
    main()
