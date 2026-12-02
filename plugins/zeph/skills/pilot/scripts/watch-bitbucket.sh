#!/usr/bin/env bash
# Watches one Bitbucket Data Center PR and prints one line per event, nothing
# on a quiet poll. Run it as an event stream; it exits when the PR merges or
# closes, or when the token is refused.
#
# Usage: watch-bitbucket.sh <pr-number | pr-url> [interval-seconds] [review|author]
#   A bare number resolves against `origin` of the current checkout.
#   interval-seconds is a positive integer, 60 by default.
#   review (default) reports every push; author skips pushes whose head is the
#   local HEAD, since those are your own.
#   Reads BITBUCKET_BASE_URL, BITBUCKET_TOKEN (HTTP access token) and
#   BITBUCKET_USERNAME (your slug, whose own comments it skips).
#
# Lines:
#   WATCHING <pr>: <state>, head <sha>, <n> comments, checks <state>
#   COMMENT <id> thread <t> by <user> on <path>: <text>
#   PUSH <old>..<new>
#   REVIEW <user> APPROVED|NEEDS_WORK|UNAPPROVED
#   CHECKS SUCCESSFUL|FAILED|INPROGRESS|NONE on <sha>[: <failed builds>]
#   UNREACHABLE <reason>, then REACHABLE once the server answers again
#   UNREADABLE <reason> when a response is not the JSON expected
#   AUTH <status>: the token was refused; exits 1
#   STATE MERGED|DECLINED: exits 0
set -uo pipefail

usage() { sed -n '2,/^set -uo/p' "$0" | sed '$d; s/^# \{0,1\}//'; }

case ${1:-} in
-h|--help) usage; exit 0 ;;
"") usage >&2; exit 2 ;;
esac
target=$1
interval=${2:-60}
mode=${3:-review}
[[ $interval =~ ^[1-9][0-9]*$ ]] || { echo "error: interval must be a positive integer of seconds, got: $interval" >&2; usage >&2; exit 2; }
case $mode in review|author) ;; *) echo "error: mode must be review or author, got: $mode" >&2; usage >&2; exit 2 ;; esac
for var in BITBUCKET_BASE_URL BITBUCKET_TOKEN BITBUCKET_USERNAME; do
	[ -n "${!var:-}" ] || { echo "error: $var is not set" >&2; exit 2; }
done

case $target in
http*) url=$target ;;
*) url=$(git remote get-url origin) || { echo "error: no origin remote; pass a PR URL" >&2; exit 2; } ;;
esac
slug=$(printf %s "$url" | sed -E 's#\.git$##; s#/pull-requests/.*$##; s#/projects/([^/]+)/repos/#/\1/#; s#.*/([^/]+)/([^/]+)$#\1/\2#')
case $target in
http*) pr=$(printf %s "$target" | sed -E 's#^.*/pull-requests/([0-9]+).*$#\1#') ;;
*) pr=$target ;;
esac
[[ $pr =~ ^[0-9]+$ ]] || { echo "error: no PR number in $target" >&2; exit 2; }

project=$(printf %s "${slug%%/*}" | tr '[:lower:]' '[:upper:]')
base=${BITBUCKET_BASE_URL%/}
root=${base%/rest/api/1.0}
api="$root/rest/api/1.0/projects/$project/repos/${slug##*/}/pull-requests/$pr"
me=$BITBUCKET_USERNAME

state_dir=${XDG_CACHE_HOME:-$HOME/.cache}/zeph/watch-bitbucket
state="$state_dir/${slug//\//-}-$pr.json"
errors="$state_dir/${slug//\//-}-$pr.err"
mkdir -p "$state_dir"

get() {
	local reply code body
	reply=$(printf 'header = "Authorization: Bearer %s"\n' "$BITBUCKET_TOKEN" |
		curl -sS --max-time 30 -K - -w '\n%{http_code}' "$1" 2>/dev/null) || { echo "curl exit $?" >&2; return 2; }
	code=${reply##*$'\n'}
	body=${reply%$'\n'*}
	case $code in
	200) ;;
	401|403) echo "$code" >&2; return 4 ;;
	*) echo "HTTP $code" >&2; return 2 ;;
	esac
	jq -e 'type == "object"' >/dev/null 2>&1 <<<"$body" || { echo "unparseable body from ${1#"$root"}" >&2; return 3; }
	printf '%s' "$body"
}

paged() {
	local page start=0 sep
	case $1 in *\?*) sep='&' ;; *) sep='?' ;; esac
	while :; do
		page=$(get "$1${sep}limit=100&start=$start") || return
		jq -e '(.values | type == "array") and (.isLastPage | type == "boolean")' >/dev/null <<<"$page" ||
			{ echo "no page shape from ${1#"$root"}" >&2; return 3; }
		jq -c '.values[]' <<<"$page"
		jq -e '.isLastPage' <<<"$page" >/dev/null && return 0
		start=$(jq -e '.nextPageStart | numbers' <<<"$page") || { echo "no nextPageStart from ${1#"$root"}" >&2; return 3; }
	done
}

snapshot() {
	local pr_body activities builds head
	pr_body=$(get "$api") || return
	activities=$(paged "$api/activities") || return
	head=$(jq -r '.fromRef.latestCommit // empty' <<<"$pr_body")
	[ -n "$head" ] || { echo "no head commit in PR" >&2; return 3; }
	builds=$(paged "$root/rest/build-status/1.0/commits/$head") || return
	{ printf '%s\n' "$pr_body"; printf '[%s]\n' "$(paste -sd, - <<<"$builds")"; printf '%s\n' "$activities"; } |
		jq -s '.[0] as $pr | .[1] as $builds | .[2:] as $acts | {
			state: $pr.state,
			head: $pr.fromRef.latestCommit,
			reviews: ([$pr.reviewers[] | {key: .user.slug, value: .status}] | from_entries),
			checks: {
				state: (if ($builds | length) == 0 then "NONE"
					elif any($builds[]; .state == "FAILED") then "FAILED"
					elif any($builds[]; .state == "INPROGRESS") then "INPROGRESS"
					else "SUCCESSFUL" end),
				failed: [$builds[] | select(.state == "FAILED") | (.name // .key)]
			},
			comments: [$acts[] | select(.action == "COMMENTED") | (.commentAnchor.path // "PR") as $path
				| .comment as $root | $root | recurse(.comments[]?)
				| {id, thread: $root.id, by: .author.slug, path: $path, text: .text}]
		}' || { echo "unparseable snapshot" >&2; return 3; }
}

pending=""
down=""

while :; do
	own_head=""
	[ "$mode" = author ] && own_head=$(git rev-parse HEAD 2>/dev/null || true)
	now=$(snapshot 2>"$errors")
	rc=$?
	if [ $rc -eq 4 ]; then
		echo "AUTH $(head -n1 "$errors") on $slug#$pr; refresh BITBUCKET_TOKEN and restart the watcher"
		exit 1
	fi
	if [ $rc -ne 0 ]; then
		kind=UNREACHABLE
		[ $rc -eq 2 ] || kind=UNREADABLE
		[ "$down" = "$kind" ] || echo "$kind $(head -n1 "$errors") on $slug#$pr"
		down=$kind; sleep "$interval"; continue
	fi
	[ -n "$down" ] && { echo "REACHABLE $slug#$pr again"; down=""; }

	if [ ! -f "$state" ]; then
		printf '%s' "$now" >"$state"
		jq -r --arg pr "$slug#$pr" '"WATCHING \($pr): \(.state), head \(.head[0:9]), \(.comments | length) comments, checks \(.checks.state); baseline saved"' <<<"$now"
		sleep "$interval"; continue
	fi

	events=$(jq -r --slurpfile old "$state" --arg me "$me" --arg own "$own_head" '
		$old[0] as $o
		| ($o.comments | map(.id)) as $seen
		| ( .comments[] | select((.id | IN($seen[])) | not) | select(.by != $me)
				| "COMMENT \(.id) thread \(.thread) by \(.by) on \(.path): \(.text | gsub("\\s+"; " ") | .[0:120])" ),
			( select(.head != $o.head and .head != $own) | "PUSH \($o.head[0:9])..\(.head[0:9])" ),
			( .reviews | to_entries[] | select(.key != $me and .value != ($o.reviews[.key] // "UNAPPROVED"))
				| "REVIEW \(.key) \(.value)" ),
			( select(.checks.state != ($o.checks.state // null) or (.checks.state != "NONE" and .head != $o.head))
				| "CHECKS \(.checks.state) on \(.head[0:9])\(if (.checks.failed | length) > 0 then ": " + (.checks.failed | join(", ")) else "" end)" )
	' <<<"$now")

	if [ "$(jq -r '.state' <<<"$now")" != OPEN ]; then
		printf '%s' "$now" >"$state"
		[ -n "$events" ] && printf '%s\n' "$events"
		jq -r --arg pr "$slug#$pr" '"STATE \(.state) \($pr); watch ended"' <<<"$now"
		exit 0
	fi

	# Reviewers post in bursts; flush once a poll adds nothing, so one wake-up covers the burst.
	if [ -n "$events" ] && [ "$events" = "$pending" ]; then
		printf '%s\n' "$events"
		printf '%s' "$now" >"$state"
		pending=""
	else
		[ -z "$events" ] && printf '%s' "$now" >"$state"
		pending=$events
	fi
	sleep "$interval"
done
