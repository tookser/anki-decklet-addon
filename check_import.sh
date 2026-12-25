#!/bin/bash
# check correctness of imports

grep -r "import ankidecklets\|from ankidecklets" ankidecklets --include="*.py" && exit 1 || exit 0