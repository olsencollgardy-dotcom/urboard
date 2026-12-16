# Quick check while working: runs only the newer part of the tests (from a marker on), in about a third of the time.
# The full run (python3 tests/test_board.py) is still the one to pass before shipping.
#   python3 tests/quick.py                 → from "# ---- v36: phone bar" to the end
#   python3 tests/quick.py "# ---- polish (v48)" → from the first line with that text (start of a section: later checks use its pages)
#   python3 tests/quick.py "    # ---- Today" "# ---- v36: phone bar" → from one marker up to (not including) another: the full suite in
#   two halves (first half, then the default), so one run never holds every page at once and Chromium can't run out of memory
import os, sys, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'test_board.py'), encoding='utf-8').read()
mark = sys.argv[1] if len(sys.argv) > 1 else '# ---- v36: phone bar'
head = src.split('    # ---- Today')[0]
i = src.index('    def mk(ctx, *scripts, url=PAGE):')
mk = src[i:src.index('\n', src.index('x.goto(url)', i)) + 1]
at = src.find(mark)
if at < 0: sys.exit(f'No line with “{mark}” in test_board.py')
start = src.rfind('\n', 0, at) + 1
tail = src[start:]
if len(sys.argv) > 2:
    stop = tail.find(sys.argv[2])
    if stop < 0: sys.exit(f'No line with “{sys.argv[2]}” after the start in test_board.py')
    end = src.index('\n    b.close()\n\nprint(')
    tail = tail[:tail.rfind('\n', 0, stop) + 1] + src[end + 1:]
code = head.replace('_T = _os.path.dirname(_os.path.abspath(__file__))', '_T = ' + repr(HERE)) + mk + tail
d = tempfile.mkdtemp(prefix='urboard-quick-')  # a fresh folder of its own, so no other .py file lying around gets imported
f = os.path.join(d, 'run.py'); open(f, 'w', encoding='utf-8').write(code)
sys.exit(subprocess.call([sys.executable, '-I', '-X', 'utf8', '-u', f], cwd=d))
