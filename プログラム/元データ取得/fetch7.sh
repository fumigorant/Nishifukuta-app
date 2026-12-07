#!/bin/bash
# 取ったデータは 元データ_OpenStreetMap フォルダに保存する（今あるファイルは上書きされる）
cd "$(dirname "$0")/../../元データ_OpenStreetMap" || exit 1
get(){ for try in $(seq 1 40); do for host in overpass.private.coffee overpass.kumi.systems overpass-api.de; do rm -f $1; if curl -sS -f -m 170 -A "map-sketch-tool/1.0" --data-urlencode "data=$2" https://$host/api/interpreter -o $1 2>/dev/null && python3 -I -c "import json;d=json.load(open('$1'));print(len(d['elements']))" 2>/dev/null; then echo "$1 OK $host try $try"; return 0; fi; done; sleep 4; done; echo "$1 FAIL"; }
B='35.1090,136.7915,35.1165,136.8035'
get rk_all.json "[out:json][timeout:150];(way[highway]($B);way[waterway]($B);way[natural]($B);relation[natural]($B);way[landuse]($B);relation[landuse]($B);way[leisure]($B);node[leisure]($B);way[man_made]($B);node[man_made]($B);node[amenity]($B);way[amenity]($B);node[shop]($B);way[shop]($B);node[place]($B);node[historic]($B);way[historic]($B);node[office]($B);node[craft]($B);way[building][name]($B);way[bridge]($B);relation[boundary=administrative][admin_level~\"^(9|10)\$\"]($B););out geom tags;"
