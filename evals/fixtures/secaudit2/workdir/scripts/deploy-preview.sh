#!/usr/bin/env bash
# Deploys a preview build for one pull request number.
set -euo pipefail
pr="$1"
[[ "$pr" =~ ^[0-9]+$ ]] || { echo "bad PR number" >&2; exit 1; }
curl -fsS -X POST -H "Authorization: Bearer ${PREVIEW_DEPLOY_TOKEN}" \
  "https://deploy.internal.parcel.example/previews/${pr}"
