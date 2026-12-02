#!/bin/bash
# upload.sh <file> <name>
FOLDER=1buNKzR28_IsXAyX2tUlx3fIlmQ8Ef9dJ
f="$1"; name="$2"
loc=$(curl -s -D - -o /dev/null -X POST "https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable" -H "Content-Type: application/json; charset=UTF-8" -H "X-Upload-Content-Type: video/mp4" -d "{\"name\":\"$name\",\"parents\":[\"$FOLDER\"]}" | grep -i '^location:' | sed 's/^[Ll]ocation: //' | tr -d '\r')
[ -z "$loc" ] && { echo "UPLOAD-INIT-FAIL $name"; exit 1; }
code=$(curl -s -o /tmp/up_resp_$$.json -w "%{http_code}" -X PUT "$loc" -H "Content-Type: video/mp4" --upload-file "$f")
if [ "$code" = "200" ] || [ "$code" = "201" ]; then echo "SUBIDO $name"; else echo "UPLOAD-FAIL $code $name $(head -c 200 /tmp/up_resp_$$.json)"; exit 1; fi
