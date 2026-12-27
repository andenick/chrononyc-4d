"""Cross-area search and local page notices for the two most recent research sets."""
from r1ao_pages import ROOT,layout,assemble,Path,sys

WARNINGS={
 'a98f86f9c271df46e7a84512eca7c9a0bc1a24498f36b7cccb7603023f610528':
 'Other entries on this page describe a fatal assault and use racial terminology.',
 '259c0374267565c07dfba669e4517c1b925244746de4b0ff5a75d8c0d145df91':
 'The author attributes an unverified account to Indigenous people and retells it in Christian terms.',
 'e184064fd6ede04ddc9bb3bba390fb88286439a8be08fbb46262e2e644dbe80c':
 'The page includes historical racial terminology.'
}
FORM="""<details id="finder">
  <summary>Search across four areas</summary>
  <label for="query">Find words in notes or citations</label>
  <input id="query" type="search" placeholder="Try ferry or hotel">
  <label for="scope">Evidence type</label>
  <select id="scope"><option value="">All types</option></select>
  <div class="tools"><span id="result-count" role="status"></span><button id="reset-query">Clear</button></div>
  <div id="results"></div>
</details>"""
STYLE="""#finder{border-block:1px solid #91a498;padding:.65rem 0;margin:0 0 1rem}
#finder summary{font-weight:650;cursor:pointer}
#finder label{display:block;margin-top:.8rem}
#finder input,#finder select{box-sizing:border-box;width:100%;background:#fffef6;color:#17393a;
  font:inherit;padding:.55rem;border:1px solid #688482}
#finder input:focus-visible,#finder summary:focus-visible{outline:3px solid #bd512c}
#finder .tools{justify-content:space-between}
#results{max-height:38vh;overflow:auto;overscroll-behavior:contain}
#results button{display:block;width:100%;font-size:.94rem;white-space:pre-line;text-align:left;
  border:0;border-top:1px solid #9cb1a4;padding:.7rem .35rem;line-height:1.35}
#results button::first-line{font-size:.79rem;font-weight:700;color:#75371d}
#results button:focus-visible{outline-offset:-3px}
"""


def searchable():
    import json
    html=layout()
    additions='const cautions='+json.dumps(WARNINGS)+';\n'
    changes=[
        ('Read the early sources','Search the historical record'),
        ('the R1AO pilot','the R1AO and R1AP pilot'),
        ('</style>',STYLE+'</style>'),('<article>','<article>'+FORM),
        ('const noticePages=new Set([',additions+'const noticePages=new Set([...Object.keys(cautions),'),
        ('label("text","This page contains language','label("text",cautions[item.sha256] || "This page contains language'),
        ('function enter(key){','function enter(key,index=0){'),
        (' show(0);',' show(index);'),
        ('enter(Object.keys(areas)[0]);',(ROOT/'viewer/reading-search.js').read_text()+'\nenter(Object.keys(areas)[0]);')]
    for key,repl in changes:
        if key not in html:raise ValueError(key)
        html=html.replace(key,repl)
    return html


if __name__=='__main__':
    assemble(*map(Path,sys.argv[1:]),extra=searchable)
