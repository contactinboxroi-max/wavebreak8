#!/bin/bash
# usage: clean.sh <home-dir> <net|nonet> <command...>
# Runs a command with a cleared environment that keeps only proxy and certificate variables (copied by name),
# HOME and PATH. "nonet" runs it in a new network namespace with only loopback up.
home="$1"; mode="$2"; shift 2
keep=()
for v in HTTPS_PROXY HTTP_PROXY https_proxy http_proxy NO_PROXY no_proxy SSL_CERT_FILE NODE_EXTRA_CA_CERTS REQUESTS_CA_BUNDLE; do
  if [ -n "${!v+x}" ]; then keep+=("$v=${!v}"); fi
done
keep+=("HOME=$home" "PATH=$PATH" "TMPDIR=$home/tmp")
mkdir -p "$home/tmp"
if [ "$mode" = "nonet" ]; then
  exec env -i "${keep[@]}" unshare -rn python3 "$(dirname "$0")/lo.py" "$@"
else
  exec env -i "${keep[@]}" "$@"
fi
