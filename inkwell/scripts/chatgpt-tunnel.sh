#!/usr/bin/env bash
# Expose Inkwell's MCP endpoint to ChatGPT through a Cloudflare quick tunnel.
# Prints the public URL to paste into ChatGPT. Ctrl+C stops it (ChatGPT then loses access).
set -euo pipefail
PORT=$(grep -A3 '^mcp:' ~/.config/inkwell/config.yaml | awk '/port:/{print $2}')
PORT=${PORT:-4748}
if ! curl -s "http://127.0.0.1:${PORT}/health" >/dev/null; then
  echo "Inkwell's MCP server is not running on port ${PORT}. Enable it in Settings → ChatGPT (and make sure Inkwell is running)."; exit 1
fi
echo "Starting tunnel to http://127.0.0.1:${PORT} …"
~/.local/bin/cloudflared tunnel --url "http://127.0.0.1:${PORT}" --no-autoupdate 2>&1 | while IFS= read -r line; do
  if [[ "$line" =~ (https://[a-z0-9-]+\.trycloudflare\.com) ]]; then
    TOKEN=$(grep -E '^\s*(export\s+)?INKWELL_MCP_TOKEN=' ~/.config/inkwell/secrets.env 2>/dev/null | sed -E 's/^[^=]*=//; s/["\x27 ]//g' | tail -1)
    echo
    echo "=========================================================="
    if [[ -n "$TOKEN" ]]; then
      echo "  Paste this as the connector URL in ChatGPT"
      echo "  (Authentication: No authentication — the secret is in the link):"
      echo
      echo "  ${BASH_REMATCH[1]}/mcp/${TOKEN}"
    else
      echo "  No token yet: Inkwell → Settings → ChatGPT → Generate token, then rerun this."
      echo "  Base URL: ${BASH_REMATCH[1]}/mcp"
    fi
    echo
    echo "  Leave this window open while you use ChatGPT. Ctrl+C to stop."
    echo "=========================================================="
    echo
  fi
done
