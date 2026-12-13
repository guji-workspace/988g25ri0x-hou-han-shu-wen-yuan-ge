export PATH=/home/user/venv-guji/bin:$PATH
set -a; . /home/user/guji-dev-secret-private/secrets.env 2>/dev/null; set +a; export GUJI_ACTOR=WYG
W=/home/user/988g25ri0x-hou-han-shu-wen-yuan-ge; export GUJI_WORKSPACE=$W
mkdir -p rc70
for v in $(python3 -c "import json;print(' '.join(sorted(json.load(open('rr_pages.json')))))"); do
 [ -f rc70/$v.done ] && continue
 [ -d /home/user/np70/$v/$v/ ] && [ -n "$(ls /home/user/np70/$v/$v | grep -v '^_' | head -1)" ] || guji products pack fetch $v --to /home/user/np70/$v --force -w $W >/dev/null 2>&1
 : > rc70/$v.tsv
 for p in $(python3 -c "import json;print(' '.join(map(str,json.load(open('rr_pages.json'))['$v'])))"); do
  python /home/user/cvdev/scripts/cut_recheck.py -w $W --book $v --products /home/user/np70/$v --net "" --raw-dir $W/data_full/$v --pages $p --out rc70/$v.$p.tsv >/dev/null 2>&1
  [ -f rc70/$v.$p.tsv ] && cat rc70/$v.$p.tsv >> rc70/$v.tsv
 done
 touch rc70/$v.done; echo $v
done
