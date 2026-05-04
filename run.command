#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

bash "$SCRIPT_DIR/run.sh"
EXIT_CODE=$?

echo
if [ "$EXIT_CODE" -eq 0 ]; then
  echo "Server stopped."
else
  echo "Failed with exit code $EXIT_CODE."
fi
echo "Press Enter to close..."
read

exit "$EXIT_CODE"