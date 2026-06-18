#!/usr/bin/env bash

set -euo pipefail

api_key_file="${HOME}/.ssh/md_kalshi.pub"
private_key_file="${HOME}/.ssh/md_kalshi"
venue="${KALSHI_VENUE:-KALSHI}"

if [[ ! -f "${api_key_file}" ]]; then
  echo "Missing Kalshi API key file: ${api_key_file}" >&2
  exit 1
fi

if [[ ! -f "${private_key_file}" ]]; then
  echo "Missing Kalshi private key file: ${private_key_file}" >&2
  exit 1
fi

export KALSHI_API_KEY
KALSHI_API_KEY="$(tr -d '\r\n' < "${api_key_file}")"

exec python md_websocket.py \
  --venue "${venue}" \
  --kalshi-key-file "${private_key_file}" \
  "$@"
