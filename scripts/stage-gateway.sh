#!/usr/bin/env bash
# Run in Google Cloud Shell with the staging project administrator account.
set -euo pipefail
project=inner-atlas-staging
region=asia-south1
service=inner-atlas-gateway-staging
backend=inner-atlas-mcp-staging
account=atlas-staging-gateway
identity="$account@$project.iam.gserviceaccount.com"
secret=atlas-staging-tester-subjects
source_dir=$(mktemp -d)
git archive HEAD:gateway | tar -x -C "$source_dir"
cloud() { gcloud --quiet --project="$project" "$@"; }
run() { cloud run services "$@" --region="$region"; }
check_private() {
  local status
  status=$(curl -sS --max-time 30 -o /dev/null -w '%{http_code}' -X POST "$backend_url/mcp")
  [[ $status == 403 || $status == 401 ]] || { echo "Unexpected backend HTTP $status"; exit 1; }
}
number=$(cloud projects describe "$project" --format='value(projectNumber)')
[[ $number == 483838473446 ]] || exit 1
gateway="$service-$number.$region.run.app"
backend_url=$(run describe "$backend" --format='value(status.url)')
check_private
read -rp 'Auth0 application Client ID (public): ' client
[[ $client =~ ^[a-zA-Z0-9_-]{32}$ ]] || { echo 'Expected a 32-character Auth0 client ID'; exit 1; }
read -rsp 'Approved tester Sub (hidden): ' subject
echo
[[ $subject =~ ^google-oauth2\|[0-9]+$ ]] || { echo 'Expected the full Google Sub'; exit 1; }
cloud services enable secretmanager.googleapis.com iam.googleapis.com
if ! cloud iam service-accounts describe "$identity" >/dev/null 2>&1; then
  cloud iam service-accounts create "$account"
fi
if ! cloud secrets describe "$secret" >/dev/null 2>&1; then
  cloud secrets create "$secret" --replication-policy=automatic
fi
version=$(printf %s "$subject" | cloud secrets versions add "$secret" --data-file=- --format='value(name)')
unset subject
version=${version##*/}
[[ $version =~ ^[0-9]+$ ]] || exit 1
cloud secrets add-iam-policy-binding "$secret" --member="serviceAccount:$identity" \
  --role=roles/secretmanager.secretAccessor >/dev/null
run add-iam-policy-binding "$backend" --member="serviceAccount:$identity" \
  --role=roles/run.invoker >/dev/null
cloud run deploy "$service" --region="$region" --source="$source_dir" \
  --service-account="$identity" --allow-unauthenticated --min-instances=0 --max-instances=1 \
  --set-secrets="TESTER_SUBJECTS=$secret:$version" \
  --set-env-vars="GATEWAY_HOST=$gateway,BACKEND_HOST=${backend_url#https://},AUTH0_HOST=inner-atlas-staging.us.auth0.com,CHATGPT_CLIENT_ID=$client"
url="https://$gateway"
curl -fsS --retry 3 "$url/.well-known/oauth-protected-resource/mcp" |
  python3 -c 'import json,sys; sys.exit(json.load(sys.stdin)["resource"] != sys.argv[1])' "$url/mcp"
status=$(curl -sS -o /dev/null -w '%{http_code}' -X POST "$url/mcp")
[[ $status == 401 ]] || { echo "Unexpected gateway HTTP $status"; exit 1; }
check_private
echo "Anonymous access denied. Verified Auth0 Identifier: $url/mcp"
