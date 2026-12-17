#!/bin/bash
# plant each failure into a fresh scratch copy of issues/8703 and run the gate; expect red each time
R=/Users/mist/Documents/git/64er-magazin.de; PY=$R/.venv/bin/python; G=/Users/mist/DNB/8703/tmp/r180/gate.py
A=/Users/mist/DNB/8703/tmp/r180/allow.tsv; S=/Users/mist/DNB/8703/tmp/r180/plant
for t in clean glued pre metashort; do
  rm -rf $S; mkdir -p $S; cp "$R"/issues/8703/*.html $S/
  case $t in
    glued) $PY - "$S/13 Das superstarke Amiga-Duett.html" <<'PYE'
import io,sys,re; f=sys.argv[1]; s=io.open(f,encoding='utf-8').read()
i=s.find('<p>', s.find('<p class="intro">')+5); j=s.find(' ', i+40)
s=s[:j]+' Text (Hans Muster/xy) weiter'+s[j:]; io.open(f,'w',encoding='utf-8').write(s)
PYE
    ;;
    pre) $PY - "$S/73 Tips &amp; Tricks zum C 16.html" <<'PYE'
import io,sys; f=sys.argv[1]; s=io.open(f,encoding='utf-8').read()
i=s.find("</code></pre>"); assert i>0; s=s[:i]+'(Hans Muster/xy)\n'+s[i:]; io.open(f,'w',encoding='utf-8').write(s)
PYE
    ;;
    metashort) $PY - "$S/14 Neue Produkte.html" <<'PYE'
import io,sys; f=sys.argv[1]; s=io.open(f,encoding='utf-8').read()
a='<meta name="author" content="jk, tr, sk, ah, dm, jk, ks, dm, gk, ks">'; assert a in s
s=s.replace(a,'<meta name="author" content="jk, tr, sk, ah, dm, jk, ks, dm, gk">'); io.open(f,'w',encoding='utf-8').write(s)
PYE
    ;;
  esac
  echo "===== PLANT: $t"; diff -r "$R"/issues/8703 $S 2>/dev/null | grep -v '^Only in' | head -6
  $PY $G $S $A | grep -v '^    [^ ]' ; $PY $G $S $A | grep -E 'Hans Muster|Neue Produkte|^\s+meta:|^\s+addr:'; $PY $G $S $A >/dev/null; echo "exit=$?"
done
rm -rf $S
