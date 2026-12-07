#!/bin/bash
# 取ったデータは 元データ_OpenStreetMap フォルダに保存する（今あるファイルは上書きされる）
cd "$(dirname "$0")/../../元データ_OpenStreetMap" || exit 1
B='35.103,136.795,35.124,136.818'
get(){ for w in 0 45 60 90 120 150 180 240; do sleep $w; rm -f $1; if curl -sS -f -m 180 -A "map-sketch-tool/1.0" --data-urlencode "data=$2" https://overpass-api.de/api/interpreter -o $1; then echo "$1 OK $(wc -c <$1)"; return 0; fi; done; echo "$1 FAIL"; }
get q2b.json "[out:json][timeout:90];(way[waterway]($B);way[natural=water]($B);relation[natural=water]($B);way[leisure~\"park|pitch|playground|sports_centre|garden\"]($B););out geom tags;"
get q2a.json "[out:json][timeout:90];way[highway~\"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link)$\"]($B);out geom tags;"
get q4.json "[out:json][timeout:90];way[building]($B);out geom tags;"
