"""Helper: print the pip install command.

This file is intentionally NOT a dependency manifest. The actual dependency
list lives in `requirements.txt` next to it (pip only reads .txt/.in files
for `pip install -r ...`, so a file named `requirements.py` would be
silently ignored).
"""
if __name__ == "__main__":
    print(
        "Dependencies are listed in 'requirements.txt'.\n"
        "Install them with:\n"
        "    pip install -r requirements.txt\n"
    )
