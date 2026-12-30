#!/bin/bash
# d.sh PORT NAME 'pose json' [n]
curl -s -m 110 --noproxy '*' -d "{\"name\":\"$2\",\"s\":$3,\"o\":{\"n\":${4:-4},\"q\":0.93}}" http://127.0.0.1:$1/
