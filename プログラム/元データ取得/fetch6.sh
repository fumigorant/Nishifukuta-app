#!/bin/bash
# 取ったデータは 元データ_OpenStreetMap フォルダに保存する（今あるファイルは上書きされる）
cd "$(dirname "$0")/../../元データ_OpenStreetMap" || exit 1
get(){ for try in $(seq 1 40); do for host in overpass.private.coffee overpass.kumi.systems overpass-api.de; do rm -f $1; if curl -sS -f -m 170 -A "map-sketch-tool/1.0" --data-urlencode "data=$2" https://$host/api/interpreter -o $1 2>/dev/null && python3 -c "import json;d=json.load(open('$1'));print(len(d['elements']))" 2>/dev/null; then echo "$1 OK $host try $try"; return 0; fi; done; sleep 4; done; echo "$1 FAIL"; }
B='35.1085,136.7900,35.1195,136.8150'
get w_roads.json "[out:json][timeout:120];way[highway~\"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|service|track|primary_link|secondary_link|tertiary_link)\$\"]($B);out geom tags;"
get w_land.json "[out:json][timeout:120];(way[landuse]($B);relation[landuse]($B);way[leisure]($B);relation[leisure]($B);way[natural]($B);relation[natural]($B);way[waterway]($B);way[amenity~\"school|kindergarten|place_of_worship|grave_yard|parking\"]($B););out geom tags;"
get b5.json "[out:json][timeout:120];way[building](35.1085,136.7900,35.1140,136.7995);out geom tags;"
get b6.json "[out:json][timeout:120];way[building](35.1140,136.7900,35.1195,136.7995);out geom tags;"
