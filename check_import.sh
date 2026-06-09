#!/bin/bash
# check correctness of imports

grep -r "import myaddon\|from myaddon" myaddon --include="*.py" && exit 1 || exit 0