"""Testes automáticos do site da Pádua Tech (Playwright + Chrome instalado).

Uso, a partir da raiz do projeto:
  python testes/test_site.py                       # testa localmente (servidor em 127.0.0.1)
  python testes/test_site.py https://israeldevbca.github.io/padua-tech/   # testa o site no ar

Opções:
  --saida ARQUIVO.json   onde salvar o resultado (padrão: só imprime)
  --capturas PASTA       onde salvar as capturas de tela (padrão: capturas/, ignorada pelo git)

Sai com código 0 se todos os critérios passarem e 1 se algum falhar.
"""
import argparse, datetime, functools, http.server, json, re, socketserver, sys, threading
from pathlib import Path
from urllib.parse import urlparse
from importlib.metadata import version
from playwright.sync_api import sync_playwright
PW_VERSION = version('playwright')

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = ['index.html', 'privacidade.html']
LARGURAS = [(1280, 900), (390, 844)]
WHATSAPP_OK = re.compile(r'^https://wa\.me/55\d{10,11}$')
NUMERO_FALSO = '5561900000000'

ap = argparse.ArgumentParser()
ap.add_argument('base_url', nargs='?', help='URL base do site no ar (termina com /). Sem ela, testa localmente.')
ap.add_argument('--saida')
ap.add_argument('--capturas', default=str(RAIZ / 'capturas'))
args = ap.parse_args()

srv = None
if args.base_url:
    base = args.base_url if args.base_url.endswith('/') else args.base_url + '/'
else:
    PORT = 8768
    H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(RAIZ))
    class S(socketserver.ThreadingMixIn, socketserver.TCPServer):
        allow_reuse_address = True; daemon_threads = True
    srv = S(('127.0.0.1', PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{PORT}/'
host_proprio = urlparse(base).netloc
capturas = Path(args.capturas); capturas.mkdir(parents=True, exist_ok=True)

def proprio(u):
    return urlparse(u).netloc == host_proprio

res = {'data': datetime.datetime.now().isoformat(timespec='seconds'), 'base_url': base,
       'ferramentas': {'playwright_python': PW_VERSION}, 'paginas': {}, 'falhas': []}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')  # usa o Google Chrome instalado no sistema
    res['ferramentas']['chrome'] = b.version
    for nome in PAGINAS:
        for w, h in LARGURAS:
            ctx = b.new_context(viewport={'width': w, 'height': h})
            pg = ctx.new_page(); reqs = []; cons = []; fails = []; status = {}
            pg.on('request', lambda r: reqs.append(r.url))
            pg.on('response', lambda r: status.__setitem__(r.url, r.status))
            pg.on('console', lambda m: cons.append(f'{m.type}: {m.text}'))
            pg.on('requestfailed', lambda r: fails.append(f'{r.url} ({r.failure})'))
            resp = pg.goto(base + nome, wait_until='load')
            pg.evaluate('document.fonts.ready')
            pg.wait_for_timeout(300)
            ext = [u for u in reqs if not proprio(u)]
            ruins = [f'{u} -> {s}' for u, s in status.items() if s >= 400]
            ancoras = pg.evaluate("[...document.querySelectorAll('a[href^=\"#\"]')].map(a=>[a.getAttribute('href'),!!document.querySelector(a.getAttribute('href'))])")
            externos = pg.evaluate("[...document.querySelectorAll('a[href^=\"http\"]')].map(a=>[a.href,a.rel])")
            internos = pg.evaluate("[...new Set([...document.querySelectorAll('a[href$=\".html\"]')].map(a=>a.href))]")
            internos_ok = [(u, pg.request.get(u).status) for u in internos]
            whats = [u for u, _ in externos if 'wa.me' in u]
            imgs = pg.evaluate("[...document.images].map(i=>[i.currentSrc,i.complete&&i.naturalWidth>0])")
            texto = pg.evaluate('document.body.innerText')
            r = dict(
                status=resp.status, total_requisicoes=len(reqs), requisicoes_externas=ext,
                requisicoes_com_falha=fails, respostas_erro=ruins, console=cons,
                cookies=ctx.cookies(), localStorage=pg.evaluate('localStorage.length'),
                sessionStorage=pg.evaluate('sessionStorage.length'),
                fontes=pg.evaluate("[...document.fonts].map(f=>f.family+' '+f.weight+' '+f.status)"),
                ancoras_quebradas=[a for a, ok in ancoras if not ok],
                links_externos=externos, links_internos=internos_ok, links_whatsapp=sorted(set(whats)),
                imagens=imgs, rolagem_horizontal=pg.evaluate('document.documentElement.scrollWidth > window.innerWidth'),
                placeholder_no_texto=('[' in texto) or (NUMERO_FALSO in pg.content()),
            )
            chave = f'{nome} {w}px'
            res['paginas'][chave] = r
            checks = {
                'status 200': r['status'] == 200,
                '0 requisições externas': not ext,
                '0 cookies': not r['cookies'],
                '0 localStorage/sessionStorage': r['localStorage'] == 0 and r['sessionStorage'] == 0,
                '0 mensagens no console': not cons,
                '0 requisições com falha': not fails and not ruins,
                '0 âncoras quebradas': not r['ancoras_quebradas'],
                'links internos 200': all(s == 200 for _, s in internos_ok),
                'links externos com noopener noreferrer': all('noopener' in rel and 'noreferrer' in rel for _, rel in externos),
                'WhatsApp com número real': all(WHATSAPP_OK.match(u) for u in whats) and NUMERO_FALSO not in ''.join(whats),
                'imagens carregadas': all(ok for _, ok in imgs),
                'sem rolagem horizontal': not r['rolagem_horizontal'],
                'sem placeholder': not r['placeholder_no_texto'],
            }
            r['criterios'] = checks
            res['falhas'] += [f'{chave}: {k}' for k, ok in checks.items() if not ok]
            tipo = 'celular' if w < 768 else 'desktop'
            pg.screenshot(path=str(capturas / f"{nome.replace('.html', '')}_{tipo}.png"), full_page=True)
            ctx.close()

    # Teste negativo de CSP: script e imagem externa injetados depois do carregamento devem ser bloqueados
    # O Chrome emite o evento 'request' mesmo para o que a CSP barra; essas tentativas falham com o motivo 'csp'
    # e não saem do navegador. Só conta como requisição externa a que não foi bloqueada.
    ctx = b.new_context(); pg = ctx.new_page(); cons = []; reqs = []; bloq_csp = []
    pg.on('console', lambda m: cons.append(m.text))
    pg.on('request', lambda r: reqs.append(r.url))
    pg.on('requestfailed', lambda r: bloq_csp.append(r.url) if r.failure == 'csp' else None)
    pg.goto(base + 'index.html', wait_until='load')
    pg.evaluate("""()=>{const s=document.createElement('script');s.textContent='window.__xss=1';document.body.appendChild(s);
      const i=document.createElement('img');i.src='https://exemplo-externo.invalid/x.png';document.body.appendChild(i);}""")
    pg.wait_for_timeout(800)
    executou = pg.evaluate('window.__xss===1')
    violacoes = [c for c in cons if 'Content Security Policy' in c]
    res['teste_negativo_csp'] = dict(script_injetado_executou=executou, violacoes_no_console=violacoes,
                                     externas_bloqueadas_pela_csp=bloq_csp,
                                     requisicoes_externas_feitas=[u for u in reqs if not proprio(u) and u not in bloq_csp])
    if executou: res['falhas'].append('CSP: script injetado executou')
    if not violacoes: res['falhas'].append('CSP: nenhuma violação registrada no console')
    if res['teste_negativo_csp']['requisicoes_externas_feitas']: res['falhas'].append('CSP: imagem externa foi requisitada')
    if not bloq_csp: res['falhas'].append('CSP: imagem externa não aparece como bloqueada')
    ctx.close(); b.close()

if srv: srv.shutdown()
res['aprovado'] = not res['falhas']
saida = json.dumps(res, indent=1, ensure_ascii=False)
if args.saida:
    Path(args.saida).write_text(saida, encoding='utf-8')
print(saida if not args.saida else f"Resultado salvo em {args.saida}")
print('APROVADO' if res['aprovado'] else 'REPROVADO:\n  ' + '\n  '.join(res['falhas']))
sys.exit(0 if res['aprovado'] else 1)
