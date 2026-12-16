from __future__ import annotations

import sys

from skport_signin.cli import main

if __name__ == "__main__":
    if len(sys.argv) == 1 and getattr(sys, "frozen", False) and sys.stdout is None:
        sys.argv.append("dashboard")
    raise SystemExit(main())


