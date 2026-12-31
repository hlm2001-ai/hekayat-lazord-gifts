#!/bin/sh
# Upscales the clips in episode-05/clips to 1080x1920 for the edit.
cd "$(dirname "$0")"; mkdir -p public/clips
for f in ../episode-05/clips/clip-*.mp4; do
  ffmpeg -y -v error -i "$f" -vf "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos+accurate_rnd:out_color_matrix=bt709,crop=1080:1920,cas=0.45" -c:v libx264 -preset fast -crf 12 -g 12 -pix_fmt yuv420p -colorspace bt709 -c:a aac -b:a 256k "public/clips/$(basename "$f")"
done
