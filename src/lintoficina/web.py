"""Interface-objeto: quadro de regras de oficina pintado à mão, com giz."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>ARA 721 — Lint Personalizado</title>
<style>
body{margin:0;background:#3b2a1c;background-image:repeating-linear-gradient(90deg,#3b2a1c 0 90px,#34261a 90px 92px);font-family:Georgia,serif;color:#f4f1e4}
.quadro{max-width:980px;margin:28px auto;background:#22392e;border:16px solid #8a5a33;border-radius:6px;box-shadow:0 18px 40px #0009,inset 0 0 90px #0006;padding:30px 42px 22px;position:relative}
.quadro:before{content:"";position:absolute;inset:0;background:radial-gradient(ellipse at 20% 30%,#ffffff14,transparent 55%),radial-gradient(ellipse at 80% 75%,#ffffff10,transparent 50%);pointer-events:none}
h1{font-family:"Segoe Print","Comic Sans MS",cursive;font-weight:normal;font-size:40px;margin:0;transform:rotate(-.6deg)}
.sub{font-family:"Segoe Print","Comic Sans MS",cursive;color:#f2d16b;transform:rotate(-.4deg)}
.regra{font-family:"Segoe Print","Comic Sans MS",cursive;font-size:18px;margin:6px 0}
.regra b{color:#f2d16b;font-weight:normal}
textarea{width:100%;height:190px;background:#1b2f25;color:#f4f1e4;border:2px dashed #cfd8c988;border-radius:4px;font-family:ui-monospace,monospace;font-size:14px;padding:12px;box-sizing:border-box}
button{background:#f2d16b;color:#22392e;border:none;border-radius:3px;padding:10px 22px;font-family:"Segoe Print",cursive;font-size:17px;cursor:pointer;box-shadow:2px 3px 0 #0007}
.giz{height:10px;background:#f4f1e4;border-radius:5px;width:90px;display:inline-block;vertical-align:middle;margin-left:18px;box-shadow:0 2px 3px #0008}
.apagador{display:inline-block;width:74px;height:22px;background:#5b4632;border-top:8px solid #2b2b2b;border-radius:3px;vertical-align:middle;margin-left:14px}
#resultado{font-family:ui-monospace,monospace;font-size:14px;white-space:pre-wrap;line-height:1.55}
.erro{color:#ff9d8a}.aviso{color:#f2d16b}.info{color:#a8c8ec}
.nota{font-family:"Segoe Print",cursive;font-size:26px;color:#f2d16b}
hr{border:none;border-top:2px dashed #cfd8c966;margin:20px 0}
</style></head><body>
<div class="quadro">
<h1>Regras da oficina ✎</h1>
<p class="sub">ARA 721 · Lint Personalizado — regra do time, escrita a giz, conferida no código</p>
<p class="regra">1. linha até <b>88</b> caracteres · 2. nada de <b>tabs</b> · 3. função em <b>snake_case</b></p>
<p class="regra">4. classe em <b>PascalCase</b> · 5. <b>eval/exec</b> nem pensar · 6. print esquecido volta pra casa</p>
<hr>
<p class="regra">Cole o código aqui e risque o quadro:</p>
<textarea id="codigo">class caixa_de_ferramentas:
    def AbrirTampa(self):
        print("abrindo")
        return eval("1 + 1")</textarea>
<p><button onclick="conferir()">Conferir com giz</button><span class="giz"></span><span class="apagador"></span></p>
<div id="resultado">carregando a demo do quadro…</div>
</div>
<script>
function mostrar(r){
  let s='<span class="nota">nota '+r.nota+'/100</span> · '+r.total+' violações em '+r.linhas+' linhas\\n';
  for(const v of r.violacoes){s+='<span class="'+v.severidade+'">linha '+v.linha+':'+v.coluna+' ['+v.severidade+'] '+v.regra+' — '+v.mensagem+'</span>\\n';}
  if(!r.violacoes.length)s+='quadro limpo, nenhuma violação!';
  document.getElementById('resultado').innerHTML=s;
}
async function conferir(){
  const codigo=document.getElementById('codigo').value;
  const r=await fetch('/api/analisar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({codigo})});
  mostrar(await r.json());
}
fetch('/api/demo').then(r=>r.json()).then(mostrar);
</script></body></html>
"""
