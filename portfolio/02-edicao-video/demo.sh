#!/usr/bin/env bash
# Gera um vídeo de teste e roda o pipeline inteiro. Saídas em ./saida/
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p saida
ffmpeg -y -loglevel error -f lavfi -i testsrc2=size=1280x720:rate=30:duration=12 \
  -f lavfi -i "sine=frequency=440:duration=12" \
  -af "volume='if(between(t,3,5)+between(t,8,9.5),0,1)':eval=frame" \
  -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest saida/bruto.mp4
./editar.sh silencio  saida/bruto.mp4 saida/sem_silencio.mp4
./editar.sh normalizar saida/sem_silencio.mp4 saida/normalizado.mp4
./editar.sh legendar  saida/normalizado.mp4 exemplo.srt saida/legendado.mp4
./editar.sh vertical  saida/legendado.mp4 saida/reels_9x16.mp4
./editar.sh thumb     saida/reels_9x16.mp4 2 saida/thumb.jpg
for f in saida/bruto.mp4 saida/sem_silencio.mp4 saida/reels_9x16.mp4; do
  printf '%-26s %ss  %s\n' "$f" \
    "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" | cut -c1-5)" \
    "$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 "$f")"
done
