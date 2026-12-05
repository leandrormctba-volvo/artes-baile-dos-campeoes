"""Grava os vídeos do pórtico (1664x768) quadro a quadro, com o Chrome sem janela.

Uso:
  python gravar.py                 -> grava tudo (abertura + todas as modalidades)
  python gravar.py xadrez truco    -> grava só as telas cujo nome contém essas palavras
  python gravar.py --foto          -> só tira fotos de teste (pasta _fotos)

Cada vídeo final = faixa do topo (1664x256) + duas colunas (256x512) + meio preto.
Qualidade: desenha em 2x e reduz (bordas mais lisas), 60 quadros/s, H.264 de alta qualidade.
Precisa: Chrome, ffmpeg e o pacote websocket-client (pip install websocket-client).
"""
import base64, json, os, re, subprocess, sys, tempfile, threading, time, queue, urllib.request
import websocket

AQUI = os.path.dirname(os.path.abspath(__file__))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
FPS = int(os.environ.get('FPS', 60))
SS = 2                      # supersampling (desenha em 2x)
PW, PH, T, C = 1664, 768, 256, 256   # pórtico, faixa do topo (1 m) e largura das colunas
PARTES = os.path.join(AQUI, '_partes'); FOTOS = os.path.join(AQUI, '_fotos'); VIDEOS = os.path.join(AQUI, 'videos')
for d in (PARTES, FOTOS, VIDEOS): os.makedirs(d, exist_ok=True)

ids = re.findall(r"\{ id: '([^']+)'", open(os.path.join(AQUI, 'comum.js'), encoding='utf-8').read())
args = [a for a in sys.argv[1:] if not a.startswith('--')]
FOTO = '--foto' in sys.argv
cenas = [(i, c) for i, c in enumerate(ids) if not args or any(a in c for a in args)]

def url(pagina, q):
    return 'file:///' + os.path.join(AQUI, pagina).replace('\\', '/') + '?gravar&' + q

# trabalhos: (pagina, query, w, h, saida)
jobs = [('lateral.html', f'w={C}&h={PH - T}', C, PH - T, 'lateral')]
jobs += [('topo.html', f'w={PW}&h={T}&cena={c}', PW, T, f'topo-{i:02d}-{c}') for i, c in cenas]

def worker(porta, fila, erros):
    perfil = tempfile.mkdtemp()
    chrome = subprocess.Popen([CHROME, '--headless=new', f'--remote-debugging-port={porta}', f'--user-data-dir={perfil}',
                               '--hide-scrollbars', '--allow-file-access-from-files', '--disable-gpu-vsync', 'about:blank'],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                alvos = json.load(urllib.request.urlopen(f'http://127.0.0.1:{porta}/json')); break
            except Exception:
                time.sleep(.2)
        alvo = next(a for a in alvos if a['type'] == 'page')
        ws = websocket.create_connection(alvo['webSocketDebuggerUrl'], max_size=None)
        n = [0]
        def cmd(metodo, **params):
            n[0] += 1
            ws.send(json.dumps({'id': n[0], 'method': metodo, 'params': params}))
            while True:
                r = json.loads(ws.recv())
                if r.get('id') == n[0]:
                    if 'error' in r: raise RuntimeError(r['error'])
                    return r.get('result', {})
        cmd('Page.enable')
        while True:
            try: pagina, q, w, h, nome = fila.get_nowait()
            except queue.Empty: break
            cmd('Emulation.setDeviceMetricsOverride', width=w, height=h, deviceScaleFactor=SS, mobile=False)
            cmd('Page.navigate', url=url(pagina, q))
            time.sleep(1.5)
            cmd('Runtime.evaluate', expression='new Promise(r=>{const c=()=>window.pronto?window.pronto.then(r):setTimeout(c,50);c()})', awaitPromise=True)
            dur = cmd('Runtime.evaluate', expression='DUR')['result']['value']
            if FOTO:
                for t in (1.0, 2.2, 4.0, 6.0):
                    cmd('Runtime.evaluate', expression=f'render({t})')
                    img = cmd('Page.captureScreenshot', format='png')['data']
                    open(os.path.join(FOTOS, f'{nome}-{t}.png'), 'wb').write(base64.b64decode(img))
                print('foto:', nome, flush=True); continue
            saida = os.path.join(PARTES, nome + '.mp4')
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-',
                                   '-vf', f'scale={w}:{h}:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '8',
                                   '-pix_fmt', 'yuv444p', saida], stdin=subprocess.PIPE)
            for i in range(int(dur * FPS)):
                cmd('Runtime.evaluate', expression=f'render({i / FPS})')
                ff.stdin.write(base64.b64decode(cmd('Page.captureScreenshot', format='png')['data']))
            ff.stdin.close(); ff.wait()
            print('parte pronta:', nome, flush=True)
        ws.close()
    except Exception as e:
        erros.append(repr(e)); print('ERRO:', e, flush=True)
    finally:
        chrome.kill()

fila = queue.Queue()
for j in jobs: fila.put(j)
erros = []
th = [threading.Thread(target=worker, args=(9400 + k, fila, erros)) for k in range(min(5, len(jobs)))]
for x in th: x.start()
for x in th: x.join()
if erros: sys.exit('Falhou: ' + '; '.join(erros))
if FOTO: sys.exit(0)

# monta o pórtico: topo em cima, coluna esquerda, coluna direita espelhada, meio preto
lateral = os.path.join(PARTES, 'lateral.mp4')
for i, c in cenas:
    topo = os.path.join(PARTES, f'topo-{i:02d}-{c}.mp4')
    final = os.path.join(VIDEOS, f'portico-{i:02d}-{c}.mp4')
    filtro = (f'color=black:s={PW}x{PH}:r={FPS}:d=10[bg];[1:v]split[l][r0];[r0]hflip[r];'
              f'[bg][0:v]overlay=0:0[a];[a][l]overlay=0:{T}[b];[b][r]overlay={PW - C}:{T}:shortest=1,format=yuv420p[v]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', topo, '-i', lateral, '-filter_complex', filtro, '-map', '[v]',
                    '-c:v', 'libx264', '-preset', 'veryslow', '-crf', '12', '-profile:v', 'high', '-tune', 'film',
                    '-r', str(FPS), '-movflags', '+faststart', final], check=True)
    print('ok:', final, flush=True)
