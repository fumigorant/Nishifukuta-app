#!/bin/bash
# 取ったデータは 元データ_OpenStreetMap フォルダに保存する（今あるファイルは上書きされる）
cd "$(dirname "$0")/../../元データ_OpenStreetMap" || exit 1
get(){ for try in $(seq 1 40); do for host in overpass.private.coffee overpass.kumi.systems; do rm -f $1; if curl -sS -f -m 170 -A "map-sketch-tool/1.0" --data-urlencode "data=$2" https://$host/api/interpreter -o $1 2>/dev/null && python3 -c "import json;d=json.load(open('$1'));print(len(d['elements']))" 2>/dev/null; then echo "$1 OK $host try $try"; return 0; fi; done; sleep 4; done; echo "$1 FAIL"; }
get q7.json '[out:json][timeout:60];(rel(12243208);rel(19852678);rel(19852679);rel(19855819);rel(19855820);rel(19857960);rel(19857961);rel(19857962);rel(19857963);rel(19857964);rel(19857965);rel(19859519);rel(19859520);rel(4041585);rel(19532889););out geom;'
i=0
for la in "35.1090,35.1140" "35.1140,35.1190"; do for lo in "136.7995,136.8070" "136.8070,136.8145"; do
 s=${la%,*}; n=${la#*,}; w=${lo%,*}; e=${lo#*,}; i=$((i+1))
 [ -s b$i.json ] && python3 -c "import json;json.load(open('b$i.json'))" 2>/dev/null && continue
 get b$i.json "[out:json][timeout:120];way[building]($s,$w,$n,$e);out geom tags;"
done; done
