#!/bin/zsh
# the web copy of the film: 720p, two passes, sized to stay under GitHub's 100 MB limit for one file
R=$PWD; T=$(mktemp -d); cd $T; I=$R/project/renders/internet_friends_1080p.mp4
V=(-vf scale=1280:-2:flags=lanczos -c:v libx264 -preset slow -tune animation -b:v 735k -maxrate 3000k -bufsize 6000k -g 96 -pix_fmt yuv420p)
ffmpeg -v error -y -i $I -an $V -pass 1 -f null /dev/null && ffmpeg -v error -y -i $I -map_metadata 0 $V -pass 2 -c:a aac -b:a 112k -movflags +faststart $R/site/media/internet-friends-720p.mp4
rm -rf $T; ls -la $R/site/media
