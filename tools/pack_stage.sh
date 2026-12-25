#!/bin/sh
# Convert the stage, notes, covers and badge renders in build/ into the game's img folder.
cd "$(dirname "$0")/build" || exit 1
webp() { ffmpeg -y -loglevel error -i "$1" -c:v libwebp -quality 88 "../../img/$2.webp"; }
for f in n_*.png; do [ -f "$f" ] || continue; k=${f#n_}; k=${k%.png}
  if [ "$k" = logo ]; then convert "$f" -trim +repage -resize 1300x logo_trim.png; webp logo_trim.png logo; elif [ "$k" = trap ]; then webp "$f" trap; else webp "$f" "../tools/icons/$k"; fi
done
for k in base beam wall spot; do [ -f r_$k.png ] && convert r_$k.png -quality 88 ../../img/$k.jpg; done
[ -f r_crowd.png ] && webp r_crowd.png crowd
for k in island pop electro rock hip country jazz latin arcade orch; do [ -f a_$k.png ] && webp a_$k.png cover_$k; done
for f in v_*_*.png; do [ -f "$f" ] || continue; k=${f%.png}; case $k in v_crowd_x) webp "$f" v_crowd ;; *) convert "$f" -sampling-factor 4:2:0 -quality 84 "../../img/$k.jpg" ;; esac; done
[ -f h_coin.png ] && webp h_coin.png h_coin
cd .. && python3 pack_icons.py
