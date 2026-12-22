from pathlib import Path
import unittest
import sys

if not __debug__:
    sys.exit("Assertions disabled. Run without -O.")
root = Path(__file__).resolve().parent
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
suite = unittest.defaultTestLoader.discover(str(root/"tests"),pattern="test_*.py")
import test_core
for key, function in sorted(vars(test_core).items()):
    if key.startswith("test_") and callable(function):
        suite.addTest(unittest.FunctionTestCase(function))
result = unittest.TextTestRunner(verbosity=2,stream=sys.stdout).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
