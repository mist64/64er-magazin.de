#!/bin/sh
# rails check: prints and logs time, active+wired GiB, swap used, workers ($1); exit 1 if over 420 GiB
W=${1:-0}
PS=$(vm_stat | awk '/page size of/{print $8}')
AW=$(vm_stat | awk -v ps=$PS '/Pages active/{a=$3}/Pages wired down/{w=$4}END{gsub(/\./,"",a);gsub(/\./,"",w);printf "%.1f",(a+w)*ps/1073741824}')
SW=$(sysctl -n vm.swapusage | sed 's/.*used = \([^ ]*\).*/\1/')
L="$(date '+%Y-%m-%d %H:%M:%S') active+wired=${AW}GiB swap_used=${SW} workers=${W}"
echo "$L" | tee -a /Users/mist/DNB/8703/tmp/crops_work/rails.log
awk -v a=$AW 'BEGIN{exit (a>420)?1:0}'
