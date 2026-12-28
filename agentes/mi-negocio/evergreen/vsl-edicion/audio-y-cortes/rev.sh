# hoja cada 1 s + negros + cuadros congelados
f=$1; o=$2; ffmpeg -v info -i $f -an -filter_complex "scale=320:-1,split=2[a][b];[a]fps=1,tile=8x10[o];[b]blackdetect=d=0.12:pic_th=0.985:pix_th=0.06,freezedetect=n=-58dB:d=1.5[n]" -map "[o]" -q:v 3 -y ${o}_%d.jpg -map "[n]" -f null - 2>&1 | grep -E 'black_start|freeze_(start|dur)'
