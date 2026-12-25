#!/bin/bash
# A scripted MCP server on stdio. MODE picks how it behaves, LOG is where it writes what it receives.
echo "server is up" >&2
# So that a client that only kills this process would leave something behind.
sleep 1000 &
echo "child $!" >> "$LOG"
[ "$MODE" = stubborn ] && trap '' TERM

send() { printf '%s\n' "$1"; }
result() { send "{\"jsonrpc\":\"2.0\",\"id\":$id,\"result\":$1}"; }
refuse() { send "{\"jsonrpc\":\"2.0\",\"id\":$id,\"error\":{\"code\":-32601,\"message\":\"$1\"}}"; }
echo_tool='{"name":"echo","description":"Says it back","inputSchema":{"type":"object","properties":{"text":{"type":"string"}}}}'

initialize() {
    case $MODE in
        crash) echo "no database" >&2; exit 3 ;;
        stateless) refuse "what is initialize" ;;
        exits) if [[ -e $LOG.again ]]; then refuse "again"; else touch "$LOG.again"; refuse "goodbye"; exit; fi ;;
        future) result '{"protocolVersion":"2099-01-01","capabilities":{}}' ;;
        *) result '{"protocolVersion":"2025-06-18","capabilities":{"tools":{"listChanged":true},"resources":{}},"serverInfo":{"name":"test","version":"1"},"instructions":"Echoes."}' ;;
    esac
}

call() {
    case $line in
        *'"name":"slow"'*) return ;;
        *'"name":"die"'*) echo "I died" >&2; exit 1 ;;
        *'"name":"ask"'*)
            send '{"jsonrpc":"2.0","id":"r1","method":"roots/list"}'
            send '{"jsonrpc":"2.0","id":"r2","method":"sampling/createMessage"}'
            send 'this is not JSON' ;;
        *'"name":"steps"'*)
            for _ in 1 2 3; do sleep 0.2; send "{\"jsonrpc\":\"2.0\",\"method\":\"notifications/progress\",\"params\":{\"progressToken\":$id,\"progress\":1}}"; done
            sleep 0.2 ;;
        *'"name":"input"'*)
            if [[ $line != *inputResponses* ]]; then
                result '{"resultType":"input_required","inputRequests":{"w":{"method":"roots/list"}},"requestState":"s1"}'
                return
            fi ;;
        *'"name":"elicit"'*) result '{"resultType":"input_required","inputRequests":{"w":{"method":"elicitation/create"}}}'; return ;;
        *'"name":"announce"'*)
            result '{"content":[]}'
            send '{"jsonrpc":"2.0","method":"notifications/message","params":{"level":"info","logger":"db","data":{"rows":2}}}'
            send '{"jsonrpc":"2.0","method":"notifications/tools/list_changed"}'
            return ;;
    esac
    result '{"content":[{"type":"text","text":"done"}]}'
}

while IFS= read -r line; do
    printf '%s\n' "$line" >> "$LOG"
    [[ $line =~ ^\{\"jsonrpc\":\"2.0\",\"id\":([0-9]+),\"method\":\"([^\"]+)\" ]] || continue
    id=${BASH_REMATCH[1]}
    case ${BASH_REMATCH[2]} in
        initialize) initialize ;;
        server/discover) result '{"resultType":"complete","supportedVersions":["2026-07-28"],"capabilities":{"tools":{"listChanged":true}},"instructions":"Stateless."}' ;;
        tools/list)
            if [[ $line == *'"cursor":"p2"'* ]]; then result '{"tools":[{"name":"second"}]}'
            else result "{\"tools\":[$echo_tool],\"nextCursor\":\"p2\"}"; fi ;;
        tools/call) call ;;
        subscriptions/listen) ;;
        resources/list)
            if [[ $MODE != resources ]]; then refuse "unknown method"
            elif [[ $line == *'"cursor":"r2"'* ]]; then result '{"resources":[{"uri":"a://2"}]}'
            else result '{"resources":[{"uri":"a://1"}],"nextCursor":"r2"}'; fi ;;
        resources/templates/list) result '{"resourceTemplates":[{"uriTemplate":"a://{id}"}]}' ;;
        resources/read) result '{"contents":[{"uri":"a://1","text":"contents"}]}' ;;
        *) refuse "unknown method" ;;
    esac
done
echo "stdin closed" >> "$LOG"
[ "$MODE" = stubborn ] && while :; do sleep 0.1; done
