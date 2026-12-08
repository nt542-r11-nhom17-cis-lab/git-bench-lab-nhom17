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

# Keep only policy fields and counts. GitHub may return 403/404 for restricted settings
# even for an authenticated repo collaborator; their status remains explicit.
capture() {
    local label=$1 endpoint=$2 filter=$3 result access
    shift 3
    if gh api "$endpoint" "$@" >"$scratch/response" 2>"$scratch/error"; then
        if result=$(jq -cs "$filter" "$scratch/response" 2>/dev/null); then
            access=accessible
        else
            access='unexpected response format'
            result=null
        fi
    else
        access=$(sed -nE 's/.*\(HTTP ([0-9]{3})\).*/HTTP \1/p' "$scratch/error")
        access=${access:-unavailable}
        result=null
    fi
    jq -cn --arg label "$label" --arg access "$access" --argjson value "$result" \
        '{check:$label,access:$access,observed:$value}'
}

org=${repo%%/*}
{
    capture 'Organization policy' "orgs/$org" '.[0] | {is_verified,two_factor_requirement_enabled,
        default_repository_permission,members_can_create_repositories,members_can_delete_repositories,
        members_can_delete_issues,members_can_create_teams}'
    capture 'Visible org owners' "orgs/$org/members?role=admin&per_page=100" '[.[][]]|length' --paginate
    capture 'Visible org App installations' "orgs/$org/installations?per_page=100" '.[0].total_count'
    capture 'Organization visibility events on sampled page' "orgs/$org/audit-log?phrase=action%3Arepo.access&per_page=20" '[.[][]|.action]|length'
    capture 'Organization ruleset events on sampled page' "orgs/$org/audit-log?phrase=action%3Arepository_ruleset&per_page=20" '[.[][]|.action]|length'
    capture 'Repository Admins' "$api/collaborators?affiliation=all&per_page=100" '[.[][]|select(.permissions.admin==true)]|length' --paginate
    capture 'External fork approval' "$api/actions/permissions/fork-pr-contributor-approval" '.[0].approval_policy'
    capture 'Enabled Actions policy' "$api/actions/permissions" '.[0]|{enabled,allowed_actions,sha_pinning_required}'
    capture 'Actions allowlist policy' "$api/actions/permissions/selected-actions" '.[0]|{github_owned_allowed,verified_allowed,patterns_allowed}'
    capture 'Secret scanning policy' "$api" '.[0].security_and_analysis // null'
    capture 'Active repository webhook TLS' "$api/hooks?per_page=100" '
        [.[][]|select(.active)]|{active:length, https:([.[]|select(.config.url|startswith("https://"))]|length),
        verify_tls:([.[]|select((.config.insecure_ssl|tostring)=="0")]|length)}' --paginate
    for env_name in trusted-decryption release-publishing; do
        capture "$env_name protection" "$api/environments/$env_name" '.[0]|{can_admins_bypass}'
        capture "$env_name allowed refs" "$api/environments/$env_name/deployment-branch-policies" '.[0].branch_policies|map({name,type})'
    done
} > "$scratch/observed.jsonl"

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
jq -n --slurpfile rules "$root/docs/default-branch-ruleset.json" \
    --slurpfile effective "$scratch/effective-rules.json" --slurpfile pr "$scratch/pr.json" '
    def contexts: [.[]|select(.type=="required_status_checks")|.parameters.required_status_checks[].context] | unique;
    ($rules[0].rules|contexts) as $wanted |
    ($effective[0]|contexts) as $active |
    ([$pr[0].checks[]|select(.conclusion=="SUCCESS" or .status=="SUCCESS")|.name]|unique) as $passed |
    {active:$active, planned:$wanted, planned_not_active:($wanted-$active), planned_without_success:($wanted-$passed)}
' > "$scratch/contexts.json"

jq -n --arg time "$(date -u +'%Y-%m-%dT%H:%M:%SZ')" \
    --slurpfile repository "$scratch/repository.json" \
    --slurpfile default_branch "$scratch/branch.json" \
    --slurpfile rulesets "$scratch/rulesets.json" \
    --slurpfile effective_rules "$scratch/effective-rules.json" \
    --slurpfile environments "$scratch/environments.json" \
    --slurpfile pull_request "$scratch/pr.json" \
    --slurpfile endpoints "$scratch/endpoints.jsonl" \
    --slurpfile observed "$scratch/observed.jsonl" \
    --slurpfile contexts "$scratch/contexts.json" \
    '{collected_at_utc:$time,repository:$repository[0],default_branch:$default_branch[0],
      rulesets:$rulesets[0],effective_rules:$effective_rules[0],environments:$environments[0],
      pull_request:$pull_request[0],admin_endpoint_access:$endpoints,
      observed_policy:$observed,required_status_contexts:$contexts[0]}'
