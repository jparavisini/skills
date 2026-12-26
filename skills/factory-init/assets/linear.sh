#!/bin/sh
set -eu

usage='usage: linear.sh <command>

Source commands for a factory whose items are Linear issues.

  intake                  the ids at factory:intake, in lower case, except the
                          items whose newest comment says the factory stopped
  read <id>               the item as JSON: title, body, labels, comments
  move <id> <to>          set the marker: add factory:<to>, remove every other factory: label
  comment <id>            post stdin as a comment
  search <text>           the ids with a comment that contains the text
  waiting                 the ids in the factory whose newest comment a person wrote
  verdict <id>            that comment, or nothing

In .factory/factory.md:

  - intake: `.factory/linear.sh intake`
  - read: `.factory/linear.sh read {id}`
  - move: `.factory/linear.sh move {id} {to}`
  - comment: `.factory/linear.sh comment {id}`
  - search: `.factory/linear.sh search "{text}"`

Needs curl, jq, LINEAR_API_KEY, and LINEAR_TEAM (the team key, such as ENG).
The labels factory:<step> must exist in the team.'

fail() { printf 'linear.sh: %s\n' "$1" >&2; exit "${2:-1}"; }
[ $# -ge 1 ] || fail "$usage" 2
: "${LINEAR_API_KEY:?linear.sh: LINEAR_API_KEY is not set}"
: "${LINEAR_TEAM:?linear.sh: LINEAR_TEAM is not set}"

gql() {
  payload=$(jq -cn --arg query "$1" --argjson variables "$2" '{query: $query, variables: $variables}')
  response=$(curl -fsS https://api.linear.app/graphql -H "Authorization: $LINEAR_API_KEY" -H 'Content-Type: application/json' --data "$payload")
  printf '%s' "$response" | jq -e 'if .errors then error(.errors | tostring) else .data end'
}
vars() {
  jq -cn --arg team "$LINEAR_TEAM" --arg a "${1:-}" --arg b "${2:-}" '{team: $team, a: $a, b: $b}'
}
label() {
  found=$(gql 'query($a: String!, $team: String!) { issueLabels(filter: {name: {eq: $a}, or: [{team: {key: {eq: $team}}}, {team: {null: true}}]}) { nodes { id } } }' "$(vars "factory:$1")")
  printf '%s' "$found" | jq -er '.issueLabels.nodes[0].id' || fail "the label factory:$1 does not exist"
}
out_of_factory='["factory:intake", "factory:person", "factory:released"]'
person_comment='(.comments.nodes | sort_by(.createdAt) | last) as $c
  | select($c != null and $c.user != null and $c.botActor == null and ($c.body | startswith("factory") | not))'

command=$1
shift
case $command in
  intake)
    [ $# -eq 0 ] || fail 'usage: linear.sh intake' 2
    found=$(gql 'query($team: String!) { issues(first: 100, filter: {team: {key: {eq: $team}}, labels: {some: {name: {eq: "factory:intake"}}}}) { nodes { identifier comments(first: 50) { nodes { body createdAt } } } } }' "$(vars)")
    printf '%s' "$found" | jq -r '.issues.nodes[]
      | select((.comments.nodes | sort_by(.createdAt) | last | .body // "") | startswith("factory stopped") | not)
      | .identifier | ascii_downcase'
    ;;
  read)
    [ $# -eq 1 ] || fail 'usage: linear.sh read <id>' 2
    found=$(gql 'query($a: String!) { issue(id: $a) { identifier title description url labels { nodes { name } } comments(first: 250) { nodes { body createdAt user { name } botActor { name } } } } }' "$(vars "$1")")
    printf '%s' "$found" | jq '.issue | {id: .identifier, title, body: .description, url, labels: [.labels.nodes[].name],
      comments: (.comments.nodes | sort_by(.createdAt) | map({author: (.user.name // .botActor.name), at: .createdAt, body}))}'
    ;;
  move)
    [ $# -eq 2 ] || fail 'usage: linear.sh move <id> <to>' 2
    to=$(label "$2")
    found=$(gql 'query($a: String!) { issue(id: $a) { labels { nodes { id name } } } }' "$(vars "$1")")
    gql 'mutation($a: String!, $b: String!) { issueAddLabel(id: $a, labelId: $b) { success } }' "$(vars "$1" "$to")" > /dev/null
    printf '%s' "$found" | jq -r --arg to "$to" '.issue.labels.nodes[] | select((.name | startswith("factory:")) and .id != $to) | .id' |
      while read -r from; do
        gql 'mutation($a: String!, $b: String!) { issueRemoveLabel(id: $a, labelId: $b) { success } }' "$(vars "$1" "$from")" > /dev/null
      done
    ;;
  comment)
    [ $# -eq 1 ] || fail 'usage: linear.sh comment <id>' 2
    body=$(cat)
    found=$(gql 'query($a: String!) { issue(id: $a) { id } }' "$(vars "$1")")
    issue=$(printf '%s' "$found" | jq -er '.issue.id')
    gql 'mutation($a: String!, $b: String!) { commentCreate(input: {issueId: $a, body: $b}) { success } }' "$(vars "$issue" "$body")" > /dev/null
    ;;
  search)
    [ $# -eq 1 ] || fail 'usage: linear.sh search <text>' 2
    found=$(gql 'query($team: String!, $a: String!) { issues(first: 50, filter: {team: {key: {eq: $team}}, comments: {some: {body: {contains: $a}}}}) { nodes { identifier title } } }' "$(vars "$1")")
    printf '%s' "$found" | jq -r '.issues.nodes[] | "\(.identifier | ascii_downcase)\t\(.title)"'
    ;;
  waiting)
    [ $# -eq 0 ] || fail 'usage: linear.sh waiting' 2
    found=$(gql 'query($team: String!, $out: [String!]) { issues(first: 100, filter: {team: {key: {eq: $team}}, and: [{labels: {some: {name: {startsWith: "factory:"}}}}, {labels: {every: {name: {nin: $out}}}}]}) { nodes { identifier comments(first: 50) { nodes { body createdAt user { id } botActor { id } } } } } }' \
      "$(vars | jq -c --argjson out "$out_of_factory" '. + {out: $out}')")
    printf '%s' "$found" | jq -r ".issues.nodes[] | $person_comment | .identifier | ascii_downcase"
    ;;
  verdict)
    [ $# -eq 1 ] || fail 'usage: linear.sh verdict <id>' 2
    found=$(gql 'query($a: String!) { issue(id: $a) { comments(first: 250) { nodes { body createdAt user { id } botActor { id } } } } }' "$(vars "$1")")
    printf '%s' "$found" | jq -r ".issue | $person_comment | \$c.body"
    ;;
  *)
    fail "$usage" 2
    ;;
esac
