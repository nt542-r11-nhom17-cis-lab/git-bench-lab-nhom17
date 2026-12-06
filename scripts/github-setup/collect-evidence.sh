#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 2 || ! $1 =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ || ! $2 =~ ^[1-9][0-9]*$ ]]; then
    echo 'Usage: collect-evidence.sh OWNER/REPO PULL_REQUEST' >&2
    exit 2
fi

repo=$1
pull_request=$2
api="repos/$repo"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

gh api "$api" |
    jq '{full_name,visibility,default_branch,allow_auto_merge,permissions}' > "$scratch/repository.json"
branch=$(jq -er .default_branch "$scratch/repository.json")
encoded_branch=$(jq -rn --arg branch "$branch" '$branch|@uri')
gh api "$api/branches/$encoded_branch" |
    jq '{name,protected,sha:.commit.sha}' > "$scratch/branch.json"
gh api "$api/rules/branches/$encoded_branch" |
    jq '[.[]|{type,parameters,ruleset_id}]' > "$scratch/effective-rules.json"
gh api --paginate "$api/rulesets?per_page=100" |
    jq -s '[.[][]|{id,name,enforcement,updated_at}]' > "$scratch/rulesets.json"
gh api "$api/environments" |
    jq '[.environments[]|{name,deployment_branch_policy,protection_rules:
           [.protection_rules[]|{type,prevent_self_review,reviewer_count:((.reviewers // [])|length)}]}]' > "$scratch/environments.json"
gh pr view "$pull_request" --repo "$repo" \
    --json number,url,state,isDraft,headRefOid,baseRefName,mergeStateStatus,reviewDecision,reviewRequests,autoMergeRequest,statusCheckRollup |
    jq '{
        number,url,state,isDraft,headRefOid,baseRefName,mergeStateStatus,reviewDecision,
        pending_review_requests:(.reviewRequests|length),
        auto_merge_scheduled:(.autoMergeRequest != null),
        checks:[.statusCheckRollup[]|{name:(.name // .context),status:(.status // .state),
                                    conclusion:.conclusion,link:(.detailsUrl // .targetUrl)}]
    }' > "$scratch/pr.json"

for endpoint in actions/permissions actions/permissions/workflow code-scanning/default-setup \
                environments/trusted-decryption/secrets hooks immutable-releases \
                vulnerability-alerts automated-security-fixes; do
    # Never retain secret names, webhook URLs or privileged endpoint payloads.
    if gh api --silent "$api/$endpoint" 2>"$scratch/error"; then
        outcome=accessible
    else
        outcome=$(sed -nE 's/.*\(HTTP ([0-9]{3})\).*/HTTP \1/p' "$scratch/error")
        outcome=${outcome:-unavailable}
    fi
    jq -cn --arg endpoint "$endpoint" --arg outcome "$outcome" '{endpoint:$endpoint,outcome:$outcome}'
done > "$scratch/endpoints.jsonl"

jq -n --arg time "$(date -u +'%Y-%m-%dT%H:%M:%SZ')" \
    --slurpfile repository "$scratch/repository.json" \
    --slurpfile default_branch "$scratch/branch.json" \
    --slurpfile rulesets "$scratch/rulesets.json" \
    --slurpfile effective_rules "$scratch/effective-rules.json" \
    --slurpfile environments "$scratch/environments.json" \
    --slurpfile pull_request "$scratch/pr.json" \
    --slurpfile endpoints "$scratch/endpoints.jsonl" \
    '{collected_at_utc:$time,repository:$repository[0],default_branch:$default_branch[0],
      rulesets:$rulesets[0],effective_rules:$effective_rules[0],environments:$environments[0],
      pull_request:$pull_request[0],admin_endpoint_access:$endpoints}'
