#!/usr/bin/env bash
set -euo pipefail

usage() {
    cat <<'USAGE'
Usage: scripts/github-setup/setup.sh [--plan|--audit|--apply] [--repo OWNER/REPO]
         [--ruleset] [--merge-team SLUG] [--org] [--codeql] [--environment]
         [--reviewer LOGIN] [--public-key FILE --private-key FILE]
         [--webhook ID --webhook-secret-file FILE]

--plan is the default and performs no API calls.
--audit runs read-only queries. Restricted endpoints are reported individually.
--apply configures repository and Actions settings plus Dependabot.
Optional flags apply the additional settings listed in the runbook.
USAGE
}

repo=nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17
mode=plan
ruleset=false
merge_team=
org_settings=false
codeql=false
environments=false
reviewers=()
public_key=
private_key=
webhook=
webhook_secret=
while (($#)); do
    case "$1" in
        --plan|--audit|--apply) mode=${1#--}; shift ;;
        --ruleset) ruleset=true; shift ;;
        --org) org_settings=true; shift ;;
        --codeql) codeql=true; shift ;;
        --environment) environments=true; shift ;;
        --repo|--merge-team|--reviewer|--public-key|--private-key|--webhook|--webhook-secret-file)
            if [[ $# -lt 2 || -z $2 || $2 == --* ]]; then
                echo "Missing value for $1" >&2
                exit 2
            fi
            case "$1" in
                --repo) repo=$2 ;;
                --merge-team) merge_team=$2 ;;
                --reviewer) reviewers+=("$2") ;;
                --public-key) public_key=$2 ;;
                --private-key) private_key=$2 ;;
                --webhook) webhook=$2 ;;
                --webhook-secret-file) webhook_secret=$2 ;;
            esac
            shift 2 ;;
        --help|-h) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
done

[[ "$repo" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]]
if [[ -n $public_key || -n $private_key ]]; then
    [[ $environments == true && -s $public_key && -s $private_key ]] || {
        echo 'Both key files and --environment are required.' >&2
        exit 2
    }
fi
if [[ -n $webhook || -n $webhook_secret ]]; then
    [[ $webhook =~ ^[0-9]+$ && -s $webhook_secret ]] || {
        echo 'A numeric --webhook and readable --webhook-secret-file are required.' >&2
        exit 2
    }
fi
if [[ -n $merge_team && ! $merge_team =~ ^[A-Za-z0-9_.-]+$ ]]; then
    echo 'Invalid team slug.' >&2
    exit 2
fi

if [[ $mode == plan ]]; then
    printf 'Repository %s\n' "$repo"
    printf 'Base changes: Actions SHA pinning and read-only token, merge methods, Dependabot alerts/updates\n'
    printf 'Optional: ruleset=%s team=%s org=%s CodeQL=%s environments=%s webhook=%s\n' \
        "$ruleset" "${merge_team:-none}" "$org_settings" "$codeql" "$environments" "${webhook:-none}"
    exit 0
fi

command -v gh >/dev/null
command -v jq >/dev/null
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
api="repos/$repo"
org=${repo%%/*}
export GH_HOST=github.com
export GH_PROMPT_DISABLED=1

report() {
    local label=$1 endpoint=$2 filter=$3
    shift 3
    printf '\n%s\n' "$label"
    if ! gh api "$endpoint" "$@" --jq "$filter"; then
        echo 'Unverified: check REST token scopes, repository plan and access.' >&2
    fi
}

metadata=$(gh api "$api")
branch=$(jq -er .default_branch <<<"$metadata")
branch_uri=$(jq -nr --arg branch "$branch" '$branch|@uri')
if [[ $mode == audit ]]; then
    jq '{full_name,visibility,default_branch,allow_merge_commit,allow_squash_merge,allow_rebase_merge,archived}' <<<"$metadata"
    report 'Effective default branch rules' "$api/rules/branches/$branch_uri" 'map({type,parameters})'
    report 'Actions' "$api/actions/permissions" '{enabled,allowed_actions,sha_pinning_required}'
    report 'Default workflow permissions' "$api/actions/permissions/workflow" .
    report 'Immutable releases' "$api/immutable-releases" .
    report 'CodeQL' "$api/code-scanning/default-setup" '{state,languages}'
    report 'Dependabot alerts (204 indicates enabled)' "$api/vulnerability-alerts" .
    report 'Dependabot security updates' "$api/automated-security-fixes" .
    report 'Environment controls' "$api/environments" '[.environments[]|{name,deployment_branch_policy,protection_rules:[.protection_rules[]|{type,prevent_self_review}]}]'
    for environment in trusted-decryption release-publishing; do
        report "$environment branch restrictions" "$api/environments/$environment/deployment-branch-policies" '.branch_policies|map({name,type})'
    done
    report 'Webhook TLS metadata' "$api/hooks?per_page=100" '.[]|{id,active,https:(.config.url|startswith("https://")),verify_tls:(.config.insecure_ssl|tostring=="0")}' --paginate
    report 'Organization privileges' "orgs/$org" '{default_repository_permission,members_can_create_repositories,two_factor_requirement_enabled,is_verified}'
    exit 0
fi

[[ $(jq -r .permissions.admin <<<"$metadata") == true ]] || {
    echo "Repository administrator access is required for $repo." >&2
    exit 1
}
[[ $(jq -r .archived <<<"$metadata") == false ]]
# Current lab workflows target main and reference refs/heads/main explicitly.
[[ $branch == main ]] || {
    echo 'Update workflow branch references before targeting a repository whose default branch differs from main.' >&2
    exit 1
}

[[ $mode == apply ]]
actions=$(gh api "$api/actions/permissions")
gh api --method GET --silent "$api/actions/permissions/workflow"
if [[ -n $public_key ]]; then
    command -v openssl >/dev/null
    pub_fingerprint=$(openssl pkey -pubin -in "$public_key" -outform DER | openssl dgst -sha256)
    key_fingerprint=$(openssl pkey -in "$private_key" -passin pass: -pubout -outform DER | openssl dgst -sha256)
    [[ $pub_fingerprint == "$key_fingerprint" ]] || {
        echo 'Artifact encryption keys do not form a pair.' >&2
        exit 2
    }
fi
if $org_settings; then
    [[ $(gh api "user/memberships/orgs/$org" --jq '.role + ":" + .state') == admin:active ]] || {
        echo 'An active organization owner must apply --org.' >&2
        exit 1
    }
fi

update_ruleset() {
    local desired=$1 name listed id live payload
    name=$(jq -er .name <<<"$desired")
    listed=$(gh api --paginate "$api/rulesets?includes_parents=false&per_page=100" | jq -sc .)
    id=$(jq -er --arg name "$name" '[.[][]|select(.name==$name)|.id] | if length > 1 then error("ambiguous ruleset") else .[0] // "" end' <<<"$listed")
    if [[ -z $id ]]; then
        gh api --method POST --silent "$api/rulesets" --input - <<<"$desired"
        return
    fi
    live=$(gh api "$api/rulesets/$id")
    # Merge rule parameters and existing check integrations, preserving any additional rule types.
    payload=$(jq -n --argjson wanted "$desired" --argjson live "$live" '
        ($live.rules // [] | map({key:.type,value:.})|from_entries) as $existing |
        $wanted | .rules as $new |
        .rules = (
            ($new | map(. as $rule | ($existing[$rule.type] // {}) * $rule |
                if .type == "required_status_checks" then
                    .parameters.required_status_checks = (
                        [.parameters.required_status_checks[], $existing.required_status_checks.parameters.required_status_checks[]?]
                        | reduce .[] as $check ({}; .[$check.context] = $check)
                        | [.[]]
                    )
                else . end)) +
            [($live.rules // [])[] | .type as $type | select(all($new[]; .type != $type))]
        )')
    gh api --method PUT --silent "$api/rulesets/$id" --input - <<<"$payload"
}

configure_environment() {
    local name=$1 endpoint current review_ids policy
    endpoint="$api/environments/$name"
    current=$(gh api "$api/environments" --jq ".environments[]|select(.name==\"$name\")")
    if [[ -n $current ]]; then
        current=$(gh api "$endpoint")
    else
        current='{}'
    fi
    if (("${#reviewers[@]}")); then
        review_ids=$resolved_reviewers
    else
        review_ids=$(jq -c '[.protection_rules[]? | select(.type=="required_reviewers") | .reviewers[] | {type,id:.reviewer.id}]' <<<"$current")
    fi
    if ! jq -e 'length >= 1 and length <= 6' >/dev/null <<<"$review_ids"; then
        echo "Provide one to six approved reviewers for $name." >&2
        exit 2
    fi
    local policies='[]'
    if jq -e '.deployment_branch_policy.custom_branch_policies == true' >/dev/null <<<"$current"; then
        policies=$(gh api --paginate "$endpoint/deployment-branch-policies?per_page=100" | jq -sc '[.[].branch_policies[]]')
        if jq -e --arg branch "$branch" 'any(.[]; .name != $branch or .type != "branch")' >/dev/null <<<"$policies"; then
            echo "Review existing additional branch/tag policies for $name before applying." >&2
            exit 1
        fi
    fi
    policy=$(jq -cn --argjson reviewers "$review_ids" --argjson existing "$current" '
        {prevent_self_review:true, reviewers:$reviewers,
         wait_timer:([$existing.protection_rules[]? | select(.type=="wait_timer") | .wait_timer][0] // 0),
         deployment_branch_policy:{protected_branches:false,custom_branch_policies:true}}')
    gh api --method PUT --silent "$endpoint" --input - <<<"$policy"
    if jq -e 'length == 0' >/dev/null <<<"$policies"; then
        gh api --method POST --silent "$endpoint/deployment-branch-policies" -f name="$branch" -f type=branch
    fi
}

if $environments; then
    resolved_reviewers='[]'
    for login in "${reviewers[@]}"; do
        [[ $login =~ ^[A-Za-z0-9-]+$ ]]
        id=$(gh api "users/$login" --jq .id)
        resolved_reviewers=$(jq -c --argjson id "$id" '. + [{type:"User",id:$id}] | unique_by(.id)' <<<"$resolved_reviewers")
    done
fi

echo "Applying repository settings to $repo"
gh api --method PATCH --silent "$api" -F allow_merge_commit=false -F allow_squash_merge=true -F allow_rebase_merge=true
gh api --method PUT --silent "$api/actions/permissions/workflow" \
    -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
jq -c '{enabled,allowed_actions,sha_pinning_required:true} | with_entries(select(.value!=null))' <<<"$actions" |
    gh api --method PUT --silent "$api/actions/permissions" --input -
gh api --method PUT --silent "$api/vulnerability-alerts"
gh api --method PUT --silent "$api/automated-security-fixes"

if $ruleset; then
    update_ruleset "$(cat "$root/docs/default-branch-ruleset.json")"
fi
if [[ -n $merge_team ]]; then
    team_id=$(gh api "orgs/$org/teams/$merge_team" --jq .id)
    [[ -n $team_id ]]
    team_rule=$(jq -cn --argjson id "$team_id" '{
        name:"CIS authorized branch updates", target:"branch", enforcement:"active",
        conditions:{ref_name:{include:["~DEFAULT_BRANCH"],exclude:[]}},
        bypass_actors:[{actor_id:$id,actor_type:"Team",bypass_mode:"pull_request"}],
        rules:[{type:"update"}]}')
    [[ $(gh api "$api/rules/branches/$branch_uri" --jq '[.[]|select(.type=="pull_request")]|length') -gt 0 ]]
    update_ruleset "$team_rule"
fi
if $org_settings; then
    gh api --method PATCH --silent "orgs/$org" -f default_repository_permission=none -F members_can_create_repositories=false
fi
if $codeql; then
    if [[ $(gh api "$api/code-scanning/default-setup" --jq .state) != configured ]]; then
        gh api --method PATCH --silent "$api/code-scanning/default-setup" -f state=configured
    fi
fi
if $environments; then
    configure_environment trusted-decryption
    configure_environment release-publishing
    if [[ -n $public_key ]]; then
        gh variable set ARTIFACT_RECIPIENT_PUBLIC_KEY_PEM --repo "$repo" < "$public_key"
        gh secret set ARTIFACT_DECRYPTION_PRIVATE_KEY_PEM --repo "$repo" --env trusted-decryption < "$private_key"
    fi
fi
if [[ -n $webhook ]]; then
    [[ $(gh api "$api/hooks/$webhook/config" --jq '.url|startswith("https://")') == true ]] || {
        echo 'Webhook must use the approved HTTPS receiver before rotating its secret.' >&2
        exit 1
    }
    jq -cn --rawfile secret "$webhook_secret" '{secret:($secret|rtrimstr("\n")|rtrimstr("\r")),insecure_ssl:"0"}
        | if (.secret|length) >= 32 then . else error("Webhook secret must have at least 32 characters") end' |
        gh api --method PATCH --silent "$api/hooks/$webhook/config" --input -
fi
echo 'Requests completed. Run --audit and verify the remaining settings and workflow runs.'
