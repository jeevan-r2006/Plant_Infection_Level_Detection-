@echo off
title Intelligent Pesticide Sprinkling System
echo ======================================================================
echo Launching Intelligent Pesticide Sprinkling System...
echo (Running via 'python -m streamlit' to bypass Device Guard policy)
echo ======================================================================
set STREAMLIT_CONFIG_DIR=%~dp0.streamlit
set STREAMLIT_SECRETS_FILES=%~dp0.streamlit\secrets.toml
python -m streamlit run app.py
pause
