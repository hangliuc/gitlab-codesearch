"""兼容旧用法：python3 main.py ..."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from gitlab_codesearch.cli import main

if __name__ == "__main__":
    main()
