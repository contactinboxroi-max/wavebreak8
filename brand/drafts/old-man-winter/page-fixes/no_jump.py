import sys
src,dst,img=sys.argv[1],sys.argv[2],sys.argv[3]
s=open(src).read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
rep('  .top .shot img { max-width: 300px; border-radius: 6px; }\n','''  .top .shot img { max-width: 300px; border-radius: 6px; }
  /* NO JUMP (owner "It's annoying that whenever I switch form 5 pack to 3 or 1 it's moving", 2026-11-17): the
     picture box and the line under it keep one height for every pack, so the buttons below stay put. The 5
     pack's faces sit in one row; One Mask's face list sits beside its line, not under it. */
  .top .shot { height: 100px; display: flex; align-items: center; justify-content: center; }
  .top .shot img { max-height: 100%; width: auto; margin: 0; }
  .pickrow { display: flex; align-items: center; justify-content: center; gap: 10px; height: 48px; margin: 0 0 10px; }
  .pickrow .what { margin: 0; line-height: 1.3; }
  .pickrow #face { margin: 0; width: auto; flex: 1 1 auto; min-width: 0; }
''')
rep('    <p class="what" id="what">One of each face</p>\n    <select id="face"','    <div class="pickrow">\n    <p class="what" id="what">One of each face</p>\n    <select id="face"')
i=s.index('<select id="face"'); j=s.index('</select>',i)+len('</select>')
s=s[:j]+'\n    </div>'+s[j:]
rep('img: () => "img/pack5.jpg" }','img: () => "'+img+'" }')
rep('''  shot.style.aspectRatio = pick === "5" ? "3 / 2" : "3 / 1";   // the 5 pack's picture is two rows''',
    '''  shot.style.aspectRatio = pick === "5" ? "5 / 1" : "3 / 1";   // the 5 pack's picture is one row of five
  shot.style.maxWidth = pick === "5" ? "100%" : "";''')
open(dst,'w').write(s)
