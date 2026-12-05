#!/bin/bash
c=$1; f=gl/$c.html
[ -s $f ] && exit 0
for i in 1 2 3; do
  curl -s -m 60 -o $f.tmp -w '%{http_code}' https://www.pmda.go.jp/PmdaSearch/iyakuDetail/GeneralList/$c > $f.code && [ "$(cat $f.code)" = 200 ] && mv $f.tmp $f && rm $f.code && sleep 0.5 && exit 0
  sleep 5
done
echo "FAIL $c" >> fail.txt
