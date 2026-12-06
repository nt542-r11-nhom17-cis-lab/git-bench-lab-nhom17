#!/usr/bin/env bash
set -euo pipefail

usage() {
    cat <<'USAGE'
Usage: scripts/github-setup/setup.sh [--plan|--audit|--apply] [--repo OWNER/REPO]
         [--merge-team SLUG] [--org]
         [--reviewer LOGIN] [--public-key FILE --private-key FILE]
         [--webhook ID --webhook-secret-file FILE]

--plan is the default and performs no API calls.
--audit runs read-only queries. Restricted endpoints are reported individually.
--apply processes all compatible policy groups independently.
CIS_MERGE_TEAM and CIS_CHECK_PR select the approved merge team and validation pull request.
CIS_ARTIFACT_PUBLIC_KEY_FILE, CIS_ARTIFACT_PRIVATE_KEY_FILE, CIS_WEBHOOK_ID and
CIS_WEBHOOK_SECRET_FILE supply optional credential rotation inputs.
USAGE
}

lab_repo=nt542-r11-nhom17-cis-lab/git-bench-lab-nhom17
repo=$lab_repo
mode=plan
merge_team=${CIS_MERGE_TEAM:-}
org_settings=false
reviewers=()
public_key=${CIS_ARTIFACT_PUBLIC_KEY_FILE:-}
private_key=${CIS_ARTIFACT_PRIVATE_KEY_FILE:-}
webhook=${CIS_WEBHOOK_ID:-}
webhook_secret=${CIS_WEBHOOK_SECRET_FILE:-}
while (($#)); do
    case "$1" in
        --plan|--audit|--apply) mode=${1#--}; shift ;;
        --ruleset|--codeql|--environment) shift ;;
        --org) org_settings=true; shift ;;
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
    [[ -s $public_key && -s $private_key ]] || {
        echo 'Both key files are required.' >&2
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
    echo 'Apply groups: repository and Actions, security, rulesets, org defaults, environments, release and webhooks.'
    printf 'Merge team: %s; validation PR: %s; key rotation: %s; webhook rotation: %s\n' \
        "${merge_team:-not supplied}" "${CIS_CHECK_PR:-8}" "${public_key:+configured}" "${webhook:-not configured}"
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
    report 'Approval for public fork PR runs' "$api/actions/permissions/fork-pr-contributor-approval" .approval_policy
    report 'Actions allowlist' "$api/actions/permissions/selected-actions" '{github_owned_allowed,verified_allowed,patterns_allowed}'
    report 'Default workflow permissions'  "$api/actions/permissions/workflow" .
    report 'Immutable releases' "$api/immutable-releases" .
    report 'CodeQL' "$api/code-scanning/default-setup" '{state,languages}'
    report 'Dependabot alerts (204 indicates enabled)' "$api/vulnerability-alerts" .
    report 'Dependabot security updates' "$api/automated-security-fixes" .
    report 'Environment controls' "$api/environments" '[.environments[]|{name,deployment_branch_policy,protection_rules:[.protection_rules[]|{type,prevent_self_review}]}]'
    for environment in trusted-decryption release-publishing; do
        report "$environment branch restrictions" "$api/environments/$environment/deployment-branch-policies" '.branch_policies|map({name,type})'
    done
    report 'Webhook TLS metadata' "$api/hooks?per_page=100" '.[]|{id,active,https:(.config.url|startswith("https://")),verify_tls:(.config.insecure_ssl|tostring=="0")}' --paginate
    report 'Repository admin count from visible collaborators' "$api/collaborators?per_page=100" '[.[]|select(.permissions.admin==true)|.login]|length' --paginate
    report 'Organization owners from visible membership' "orgs/$org/members?role=admin&per_page=100" 'length' --paginate
    report 'Organization privileges'  "orgs/$org" '{default_repository_permission,members_can_create_repositories,two_factor_requirement_enabled,is_verified}'
    report 'Organization visibility audit events' "orgs/$org/audit-log?phrase=action%3Arepo.access&per_page=20" '[.[]|{action,repo,created_at}]'
    report 'Organization ruleset audit events' "orgs/$org/audit-log?phrase=action%3Arepository_ruleset&per_page=20" '[.[]|{action,repo,created_at}]'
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
        if [[ $name == release-publishing && $review_ids == '[]' ]]; then
            review_ids=$(gh api "$api/environments/trusted-decryption" |
                jq -c '[.protection_rules[]? | select(.type=="required_reviewers") | .reviewers[] | {type,id:.reviewer.id}]')
        fi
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

step_failures=0
step() {
    local label=$1 status
    shift
    printf '\n[%s]\n' "$label"
    set +e
    (set -euo pipefail; "$@")
    status=$?
    set -e
    case "$status" in
        0) printf 'APPLIED / VERIFIED: %s\n' "$label" ;;
        3) printf 'ACTION REQUIRED: %s\n' "$label" >&2 ; step_failures=$((step_failures + 1)) ;;
        *) printf 'API OR VALIDATION FAILED (%s): %s\n' "$status" "$label" >&2 ; step_failures=$((step_failures + 1)) ;;
    esac
    return 0
}

enable_actions_policy() {
    local previous wanted baseline settings
    previous=$(gh api "$api/actions/permissions")
    if jq -e '.enabled == false or .allowed_actions == "local_only"' >/dev/null <<<"$previous"; then
        echo 'Existing Actions disabled/local-only setting requires an explicit policy review.'
        return 3
    fi
    baseline=$(jq -ce '{enabled,allowed_actions,sha_pinning_required} | with_entries(select(.value!=null))' <<<"$previous")
    wanted=$(jq -c '.allowed_actions="selected" | .sha_pinning_required=true' <<<"$baseline")
    settings=$(jq -ce '{github_owned_allowed,verified_allowed,patterns_allowed}' "$root/docs/github-actions-allowlist.json")
    gh api --method PUT --silent "$api/actions/permissions" --input - <<<"$wanted"
    if ! gh api --method PUT --silent "$api/actions/permissions/selected-actions" --input - <<<"$settings"; then
        echo 'Allowlist failed; restoring the original Actions policy.' >&2
        gh api --method PUT --silent "$api/actions/permissions" --input - <<<"$baseline"
        return 1
    fi
    gh api "$api/actions/permissions" --jq '{enabled,allowed_actions,sha_pinning_required}'
    gh api "$api/actions/permissions/selected-actions" --jq '{github_owned_allowed,verified_allowed,patterns_allowed}'
}

apply_branch_rules() {
    local checks contexts missing
    # Validate every required context on the current candidate PR before requiring it.
    checks=$(gh pr view "${CIS_CHECK_PR:-8}" --repo "$repo" --json baseRefName,statusCheckRollup)
    jq -e --arg branch "$branch" '.baseRefName == $branch' >/dev/null <<<"$checks"
    contexts=$(jq -c '[.rules[]|select(.type=="required_status_checks")|.parameters.required_status_checks[].context]' \
        "$root/docs/default-branch-ruleset.json")
    missing=$(jq -cr --argjson wanted "$contexts" '
        [.statusCheckRollup[]|select(.conclusion=="SUCCESS" or .state=="SUCCESS")|.name // .context] as $ok
        | $wanted - $ok' <<<"$checks")
    if [[ $missing != '[]' ]]; then
        printf 'Keep the active rule until these PR contexts have succeeded: %s\n' "$missing"
        return 3
    fi
    update_ruleset "$(cat "$root/docs/default-branch-ruleset.json")"
}

apply_merge_team() {
    local team_id team_rule
    if [[ -z $merge_team ]]; then
        echo 'Set CIS_MERGE_TEAM to the approved org team slug.'
        return 3
    fi
    team_id=$(gh api "orgs/$org/teams/$merge_team" --jq .id)
    [[ $team_id =~ ^[0-9]+$ ]]
    [[ $(gh api "$api/rules/branches/$branch_uri" --jq '[.[]|select(.type=="pull_request")]|length') -gt 0 ]]
    team_rule=$(jq -cn --argjson id "$team_id" '{
        name:"CIS authorized branch updates", target:"branch", enforcement:"active",
        conditions:{ref_name:{include:["~DEFAULT_BRANCH"],exclude:[]}},
        bypass_actors:[{actor_id:$id,actor_type:"Team",bypass_mode:"pull_request"}],
        rules:[{type:"update"}]}')
    update_ruleset "$team_rule"
}

apply_org_settings() {
    if [[ $(gh api "user/memberships/orgs/$org" --jq '.role + ":" + .state') != admin:active ]]; then
        echo 'An active organization Owner must apply organization defaults.'
        return 3
    fi
    gh api --method PATCH --silent "orgs/$org" -f default_repository_permission=none \
        -F members_can_create_repositories=false -F dependabot_alerts_enabled_for_new_repositories=true \
        -F dependabot_security_updates_enabled_for_new_repositories=true \
        -F dependency_graph_enabled_for_new_repositories=true
}

apply_codeql() {
    if [[ $(gh api "$api/code-scanning/default-setup" --jq .state) != configured ]]; then
        gh api --method PATCH --silent "$api/code-scanning/default-setup" -f state=configured
    fi
}

apply_environment() {
    local name=$1 resolved_reviewers='[]' login id
    for login in "${reviewers[@]}"; do
        [[ $login =~ ^[A-Za-z0-9-]+$ ]]
        id=$(gh api "users/$login" --jq .id)
        resolved_reviewers=$(jq -c --argjson id "$id" '. + [{type:"User",id:$id}] | unique_by(.id)' <<<"$resolved_reviewers")
    done
    configure_environment "$name"
}

apply_decryption_keys() {
    local pub_fingerprint key_fingerprint
    if [[ -z $public_key ]]; then
        gh api --silent "$api/actions/variables/ARTIFACT_RECIPIENT_PUBLIC_KEY_PEM"
        gh api --silent "$api/environments/trusted-decryption/secrets/ARTIFACT_DECRYPTION_PRIVATE_KEY_PEM"
        return
    fi
    pub_fingerprint=$(openssl pkey -pubin -in "$public_key" -outform DER | openssl dgst -sha256)
    key_fingerprint=$(openssl pkey -in "$private_key" -passin pass: -pubout -outform DER | openssl dgst -sha256)
    [[ $pub_fingerprint == "$key_fingerprint" ]] || { echo 'Artifact encryption key pair does not match.' >&2; return 1; }
    gh variable set ARTIFACT_RECIPIENT_PUBLIC_KEY_PEM --repo "$repo" <"$public_key"
    gh secret set ARTIFACT_DECRYPTION_PRIVATE_KEY_PEM --repo "$repo" --env trusted-decryption <"$private_key"
}

apply_webhooks() {
    local hooks id url_secure
    hooks=$(gh api --paginate "$api/hooks?per_page=100" | jq -sc '[.[][]]')
    while IFS= read -r id; do
        gh api --method PATCH --silent "$api/hooks/$id/config" -f insecure_ssl=0
    done < <(jq -r '.[] | select(.active and (.config.url|startswith("https://")) and (.config.insecure_ssl|tostring!="0"))|.id' <<<"$hooks")
    if jq -e 'any(.[]; .active and (.config.url|startswith("https://")|not))' >/dev/null <<<"$hooks"; then
        echo 'An active webhook has a non-HTTPS destination. Configure the approved receiver first.'
        return 3
    fi
    if [[ -n $webhook ]]; then
        url_secure=$(gh api "$api/hooks/$webhook/config" --jq '.url|startswith("https://")')
        [[ $url_secure == true ]]
        jq -cn --rawfile secret "$webhook_secret" '{secret:($secret|rtrimstr("\n")|rtrimstr("\r")),insecure_ssl:"0"}
            | if (.secret|length) >= 32 then . else error("Webhook secret must have at least 32 characters") end' |
            gh api --method PATCH --silent "$api/hooks/$webhook/config" --input -
    fi
    if jq -e 'any(.[]; .active)' >/dev/null <<<"$hooks"; then
        echo 'Confirm HMAC and replay protection in each active receiving application.'
    else
        echo 'No active repository webhook.'
    fi
}

apply_release_guard() {
    local tag_rule
    tag_rule='{"name":"CIS immutable version tags","target":"tag","enforcement":"active","conditions":{"ref_name":{"include":["refs/tags/v*"],"exclude":[]}},"bypass_actors":[],"rules":[{"type":"deletion"},{"type":"update"}]}'
    update_ruleset "$tag_rule"
    gh api --method PUT --silent "$api/immutable-releases"
    # Avoid enabling the workflow while the environment can bypass approvals.
    if ! gh api "$api/environments/release-publishing" | jq -e --arg branch "$branch" '
        .can_admins_bypass == false and .deployment_branch_policy.custom_branch_policies == true and
        any(.protection_rules[]?; .type == "required_reviewers" and .prevent_self_review and (.reviewers|length)>0)
        ' >/dev/null; then
        echo 'Disable administrative bypass for release-publishing in the GitHub UI; then rerun --apply.'
        return 3
    fi
    gh api --paginate "$api/environments/release-publishing/deployment-branch-policies?per_page=100" |
        jq -es --arg branch "$branch" '[.[].branch_policies[] | {name,type}] == [{name:$branch,type:"branch"}]' >/dev/null
    gh variable set CIS_RELEASE_ENABLED --repo "$repo" --env release-publishing --body true
}

echo "Applying independent policy groups to $repo"
step 'Repository merge settings and permission for automatic merge' gh api --method PATCH --silent "$api" \
    -F allow_merge_commit=false -F allow_squash_merge=true -F allow_rebase_merge=true -F allow_auto_merge=true
step 'GitHub Actions least-privilege token' gh api --method PUT --silent "$api/actions/permissions/workflow" \
    -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
if [[ $(jq -r .visibility <<<"$metadata") == public ]]; then
    step 'Require maintainer approval for external fork PR workflows' gh api --method PUT --silent \
        "$api/actions/permissions/fork-pr-contributor-approval" -f approval_policy=all_external_contributors
fi
step 'Pinned GitHub Actions allowlist' enable_actions_policy
step 'Dependabot alerts' gh api --method PUT --silent "$api/vulnerability-alerts"
step 'Dependabot security updates' gh api --method PUT --silent "$api/automated-security-fixes"
step 'Secret scanning and push protection' gh api --method PATCH --silent "$api" --input - \
    <<< '{"security_and_analysis":{"secret_scanning":{"status":"enabled"},"secret_scanning_push_protection":{"status":"enabled"}}}'
step 'Default CodeQL' apply_codeql
step 'Protected default-branch ruleset' apply_branch_rules
step 'Team-only branch updates' apply_merge_team
if [[ $repo == "$lab_repo" || $org_settings == true ]]; then
    step 'Organization member privileges and security defaults' apply_org_settings
fi
step 'Protected decryption environment' apply_environment trusted-decryption
step 'Protected release environment' apply_environment release-publishing
step 'Decryption key scope' apply_decryption_keys
step 'Version tags, immutable releases and protected release opt-in' apply_release_guard
step 'Repository webhook TLS' apply_webhooks

printf '\nIncomplete groups: %s. Use --audit to collect observed settings.\n' "$step_failures"
if ((step_failures)); then exit 1; fi
