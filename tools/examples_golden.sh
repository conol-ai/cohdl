#!/bin/sh
# Keep the existing worktree + optional label interface for library batches.
exec python3 -I "$(dirname "$0")/examples_golden.py" "$@"
