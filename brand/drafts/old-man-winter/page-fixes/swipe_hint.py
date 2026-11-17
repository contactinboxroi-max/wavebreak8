import sys
src,dst,base=sys.argv[1],sys.argv[2],sys.argv[3]=='base'
s=open(src).read()
a='  .top .shot { background: none; border: 0; margin: 0 0 6px; }\n'
assert s.count(a)==1
s=s.replace(a,'''  /* SWIPE HINT (owner "Add something so that whoever views it knows it's scrollable", 2026-11-17): a count on
     the pictures and four dots under them, the lit one following the swipe. */
  .galwrap { position: relative; max-width: 600px; margin: 0 auto; background: #fff; border-bottom: 1px solid var(--line); }
  .galwrap .gal { border-bottom: 0; padding-bottom: 6px; }
  .galn { position: absolute; top: 20px; right: 16px; background: rgba(17,17,17,.72); color: #fff; font-size: 13px; font-weight: bold; line-height: 1.4; padding: 3px 10px; border-radius: 12px; pointer-events: none; }
  .dots { display: flex; justify-content: center; gap: 8px; padding: 4px 0 12px; }
  .dots i { width: 8px; height: 8px; border-radius: 50%; background: var(--line); }
  .dots i.on { background: var(--deep); }
'''+a)
a='<div class="gal">\n'
assert s.count(a)==1
s=s.replace(a,'<div class="galwrap">\n<div class="gal" id="gal">\n')
i=s.index('<div class="gal" id="gal">'); j=s.index('</div>',i)+len('</div>')
s=s[:j]+'''
<span class="galn" id="galn">1 / 4 &rarr;</span>
<div class="dots" id="dots" aria-hidden="true"><i class="on"></i><i></i><i></i><i></i></div>
</div>'''+s[j:]
a='const bar = document.getElementById("stick"), shot = document.getElementById("packimg");'
assert s.count(a)==1, s.count(a)
s=s.replace(a,'''// SWIPE HINT: the count and the lit dot follow the picture nearest the middle of the strip.
{
  const gal = document.getElementById("gal"), figs = [...gal.children], dots = [...document.getElementById("dots").children];
  gal.addEventListener("scroll", () => {
    const mid = gal.scrollLeft + gal.clientWidth / 2;
    let n = 0;
    figs.forEach((f, k) => { if (Math.abs(f.offsetLeft + f.offsetWidth / 2 - mid) < Math.abs(figs[n].offsetLeft + figs[n].offsetWidth / 2 - mid)) n = k; });
    dots.forEach((d, k) => d.classList.toggle("on", k === n));
    document.getElementById("galn").innerHTML = (n + 1) + " / " + figs.length + (n < figs.length - 1 ? " &rarr;" : "");
  }, { passive: true });
}
'''+a)
if base: s=s.replace('<title>','<base href="https://wavebreak8.pages.dev/masks/">\n<title>',1)
open(dst,'w').write(s)
