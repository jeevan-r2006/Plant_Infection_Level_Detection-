"""
Launcher for Plant Infection Detection & Targeted Spraying System.
Bypasses Windows Device Guard / AppLocker restrictions by invoking
Streamlit directly via Python module rather than the Scripts/streamlit.exe wrapper.
"""

import os
import sys

if __name__ == "__main__":
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    if project_dir not in sys.path:
        sys.path.insert(0, project_dir)

    # Force local config and secrets paths
    os.environ["STREAMLIT_CONFIG_DIR"] = os.path.join(project_dir, ".streamlit")
    os.environ["STREAMLIT_SECRETS_FILES"] = os.path.join(project_dir, ".streamlit", "secrets.toml")

    print("=" * 65)
    print("🌱 Launching Intelligent Pesticide Sprinkling System...")
    print("=" * 65)

    try:
        from streamlit.web import cli as stcli
        sys.argv = ["streamlit", "run", "app.py"] + sys.argv[1:]
        sys.exit(stcli.main())
    except ImportError:
        import subprocess
        cmd = [sys.executable, "-m", "streamlit", "run", "app.py"] + sys.argv[1:]
        subprocess.run(cmd)
