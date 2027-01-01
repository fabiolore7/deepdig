P="v/bin/python scene.py exp=0.55"
$P out=f/hero w=1170 spp=90
$P scene=shelf out=f/shelf w=1170 spp=110
for i in 0 1 2 3 4 5; do $P out=f/arm$i w=1170 spp=60 arm=$(echo "scale=1;$i/5"|bc) crop=.19,.7755,.53,.9 ; done
sed -n 1p /dev/null
$P out=f/m w=780 spp=16 dance=0,24,24
echo ALLDONE
