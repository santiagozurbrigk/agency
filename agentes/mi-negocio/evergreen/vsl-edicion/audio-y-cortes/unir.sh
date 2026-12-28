v=$1; V=${v^^}; cd /tmp/claude-0/s/920520470494/scratchpad
ls rem/partes/${V}_?????.mp4 | sort | sed "s#^#file '$PWD/#;s#\$#'#" > l_$v.txt
ffmpeg -v error -y -f concat -safe 0 -i l_$v.txt -i final_$v.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest VSL${v#v}_editado.mp4
