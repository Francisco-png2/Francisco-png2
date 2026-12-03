#!/usr/bin/env bash
# Pipeline de edição de vídeo para lançamentos (ffmpeg), operado via Claude Code.
#   ./editar.sh cortar     entrada.mp4 inicio fim saida.mp4   # recorte sem reencode
#   ./editar.sh silencio   entrada.mp4 saida.mp4              # remove pausas (jump cut automático)
#   ./editar.sh legendar   entrada.mp4 legenda.srt saida.mp4  # legenda queimada estilo Reels
#   ./editar.sh vertical   entrada.mp4 saida.mp4              # 16:9 -> 9:16 (Reels/TikTok/Shorts)
#   ./editar.sh thumb      entrada.mp4 segundo saida.jpg      # frame para thumbnail
#   ./editar.sh normalizar entrada.mp4 saida.mp4              # áudio em -14 LUFS (padrão YouTube/IG)
set -euo pipefail
cmd=${1:?comando}; shift
case "$cmd" in
  cortar)    ffmpeg -y -loglevel error -ss "$2" -to "$3" -i "$1" -c copy "$4" ;;
  silencio)  # detecta pausas e corta vídeo+áudio juntos (jump cut)
             dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1")
             keep=$(ffmpeg -hide_banner -i "$1" -af silencedetect=n=-35dB:d=0.4 -f null - 2>&1 |
               awk -v D="$dur" '/silence_start/{s=$NF; if(s>p+0.05) k=k sprintf("between(t,%.3f,%.3f)+",p,s)}
                                /silence_end/{split($0,a,"silence_end: "); split(a[2],b," "); p=b[1]}
                                END{if(D>p+0.05) k=k sprintf("between(t,%.3f,%.3f)",p,D); else sub(/\+$/,"",k); print k}' p=0)
             ffmpeg -y -loglevel error -i "$1" \
               -vf "select='$keep',setpts=N/FRAME_RATE/TB" -af "aselect='$keep',asetpts=N/SR/TB" "$2" ;;
  legendar)  ffmpeg -y -loglevel error -i "$1" \
               -vf "subtitles=$2:force_style='FontName=DejaVu Sans,FontSize=16,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=3,Alignment=2,MarginV=60'" \
               -c:a copy "$3" ;;
  vertical)  ffmpeg -y -loglevel error -i "$1" -filter_complex \
               "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" \
               -c:a copy "$2" ;;
  thumb)     ffmpeg -y -loglevel error -ss "$2" -i "$1" -frames:v 1 -q:v 2 "$3" ;;
  normalizar) ffmpeg -y -loglevel error -i "$1" -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy "$2" ;;
  *) echo "comando desconhecido: $cmd" >&2; exit 1 ;;
esac
echo "ok: $cmd"
