"""Run v64 and v65 fixtures only. Uses the same isolated pages as test_board."""
from pathlib import Path
import sys
import os

p = Path(__file__).with_name('test_board.py').resolve()
s = p.read_text(encoding="utf-8")
a = (s[:s.index('    pg = page()')]
     + s[s.index('    # ---- v58:'):s.index('    ST = lambda x:',s.index('    # ---- v58:'))]
     + s[s.index('    # ---- v64:'):s.index('    # END v65')])
a += "\n    b.close()\nsys.exit(1 if fails else 0)"
exec(compile(a,str(p),"exec"),{"__file__":str(p)})
