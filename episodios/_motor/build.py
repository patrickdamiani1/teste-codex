import json,html,sys,os
M=os.path.dirname(os.path.abspath(__file__));E=os.path.dirname(M)
base=open(M+'/base.html').read()
js=lambda f:open(M+'/'+f).read()
for ep in sys.argv[1:] or ['ultima-pessoa','lua','sorvete']:
    d=json.load(open(f'{E}/{ep}/roteiro.json'))
    r=d['roteiro']
    page=(base.replace('{{TITLE}}',html.escape(d['title'])).replace('{{SEARCH}}',d['search']).replace('{{EPLABEL}}',d['eplabel'])
          .replace('{{H0}}',html.escape(r[0]['h'])).replace('{{T0}}',html.escape(r[0]['n'])).replace('{{SECTION}}',d['section']).replace('{{FOOTER}}',d['footer']))
    script=(js('desenho.js')+js('personagens.js')+'\nconst ROTEIRO='+json.dumps(r,ensure_ascii=False)+';\n'+open(f'{E}/{ep}/cenas.js').read()
            +'const scenes=ROTEIRO.map((s,k)=>({...s,art:ART[k]}));\n'+js('player.js')+d['bars']+js('boot.js'))
    open(f'{E}/{ep}/index.html','w').write(page+'<script>\n{\n'+script+'}\n</script>\n</body>\n</html>\n')
    print('built',ep,len(r))
