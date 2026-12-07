#!/bin/bash
# 取ったデータは 元データ_OpenStreetMap フォルダに保存する（今あるファイルは上書きされる）
cd "$(dirname "$0")/../../元データ_OpenStreetMap" || exit 1
get(){ for try in 1 2 3 4 5 6; do for host in overpass.private.coffee overpass.kumi.systems overpass-api.de; do rm -f $1; if curl -sS -f -m 170 -A "map-sketch-tool/1.0" --data-urlencode "data=$2" https://$host/api/interpreter -o $1 2>/dev/null && python3 -c "import json;d=json.load(open('$1'));print(len(d['elements']))" 2>/dev/null; then echo "$1 OK $host"; return 0; fi; done; sleep 30; done; echo "$1 FAIL"; }
i=0
for la in "35.1090,35.1140" "35.1140,35.1190"; do for lo in "136.7995,136.8070" "136.8070,136.8145"; do
 s=${la%,*}; n=${la#*,}; w=${lo%,*}; e=${lo#*,}; i=$((i+1))
 get b$i.json "[out:json][timeout:120];way[building]($s,$w,$n,$e);out geom tags;"
done; done
