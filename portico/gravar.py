"""Grava a apresentação do pórtico (index.html) em vídeo MP4 de 1664x768, quadro a quadro, com o Chrome sem janela.

Uso:
  python gravar.py               -> um vídeo por tela (videos/portico-00-abertura.mp4 ...) + o completo (todas em sequência)
  python gravar.py xadrez truco  -> só as telas cujo nome contém essas palavras
  python gravar.py --foto        -> só tira fotos de teste (pasta _fotos)

Qualidade: 1664x768 exatos, 30 quadros/s, H.264 de alta qualidade.
Precisa: Chrome, ffmpeg e o pacote websocket-client (pip install websocket-client).
"""
import base64, shutil, json, os, queue, re, subprocess, sys, tempfile, threading, time, urllib.request
import websocket

AQUI = os.path.dirname(os.path.abspath(__file__))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
FPS = int(os.environ.get('FPS', 30))
SS = int(os.environ.get('SS', 1))   # 1 = tamanho exato do painel (2 = desenha em 2x e reduz, bem mais lento)
W, H = 1664, 768
WORKERS = int(os.environ.get('WORKERS', 4))
TEMP = tempfile.mkdtemp(prefix='portico-'); FOTOS = os.path.join(AQUI, '_fotos'); VIDEOS = os.path.join(AQUI, 'videos')
for d in (FOTOS, VIDEOS): os.makedirs(d, exist_ok=True)
FOTO = '--foto' in sys.argv
PAGINA = 'file:///' + os.path.join(AQUI, 'index.html').replace('\\', '/') + '?gravar'

IDS = re.findall(r"\{ id: '([^']+)'", open(os.path.join(AQUI, 'comum.js'), encoding='utf-8').read())
args = [a for a in sys.argv[1:] if not a.startswith('--')]
CENAS = [(i, c) for i, c in enumerate(IDS) if not args or any(a in c for a in args)]


def fechar(proc):
    # fecha o Chrome e todos os processos filhos dele
    subprocess.run(['taskkill', '/F', '/T', '/PID', str(proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def abrir(porta):
    perfil = tempfile.mkdtemp()
    chrome = subprocess.Popen([CHROME, '--headless=new', f'--remote-debugging-port={porta}', f'--user-data-dir={perfil}',
                               '--hide-scrollbars', '--allow-file-access-from-files', '--disable-gpu-vsync', 'about:blank'],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
    cmd('Emulation.setDeviceMetricsOverride', width=W, height=H, deviceScaleFactor=SS, mobile=False)
    cmd('Page.navigate', url=PAGINA)
    time.sleep(2)
    cmd('Runtime.evaluate', expression='new Promise(r=>{const c=()=>window.pronto?window.pronto.then(r):setTimeout(c,50);c()})', awaitPromise=True)
    return chrome, ws, cmd


def foto():
    chrome, ws, cmd = abrir(9500)
    try:
        D = cmd('Runtime.evaluate', expression='D')['result']['value']
        for g in (0.9, 2.0, 5.0, D + 0.6, D + 5, 5 * D + 5, 13 * D + 5):
            cmd('Runtime.evaluate', expression=f'render({g})')
            open(os.path.join(FOTOS, f'g{g:06.1f}.png'), 'wb').write(base64.b64decode(cmd('Page.captureScreenshot', format='png', optimizeForSpeed=True)['data']))
            print('foto', g, flush=True)
    finally:
        ws.close(); fechar(chrome)


def nome_video(i, c):
    return os.path.join(VIDEOS, f'portico-{i:02d}-{c}.mp4')


def trabalhador(k, fila, erros):
    try:
        chrome, ws, cmd = abrir(9400 + k)
        D = cmd('Runtime.evaluate', expression='D')['result']['value']
        while True:
            try: i, c = fila.get_nowait()
            except queue.Empty: break
            temp = os.path.join(TEMP, f'portico-{i:02d}-{c}.mp4')
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-',
                                   '-vf', f'scale={W}:{H}:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '12',
                                   '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-movflags', '+faststart',
                                   temp], stdin=subprocess.PIPE)
            ini, total = round(i * D * FPS), round(D * FPS)
            for f in range(total):
                cmd('Runtime.evaluate', expression=f'render({(ini + f) / FPS})')
                ff.stdin.write(base64.b64decode(cmd('Page.captureScreenshot', format='png', optimizeForSpeed=True)['data']))
                if f % (FPS * 2) == 0: print(f'{c}: {f * 100 // total}%', flush=True)
            ff.stdin.close()
            if ff.wait() != 0: raise RuntimeError('ffmpeg falhou em ' + c)
            shutil.move(temp, nome_video(i, c))   # só aparece na pasta quando está completo
            print(f'pronto: portico-{i:02d}-{c}.mp4', flush=True)
        ws.close(); fechar(chrome)
    except Exception as e:
        erros.append(repr(e)); print('ERRO', k, e, flush=True)


if FOTO:
    foto(); sys.exit(0)

fila = queue.Queue()
for x in CENAS: fila.put(x)
erros = []
th = [threading.Thread(target=trabalhador, args=(k, fila, erros)) for k in range(min(WORKERS, len(CENAS)))]
for x in th: x.start()
for x in th: x.join()
if erros: sys.exit('Falhou: ' + '; '.join(erros))

# vídeo completo: todas as telas em sequência (só junta, sem perder qualidade)
if not args:
    lista = os.path.join(VIDEOS, '_lista.txt')
    with open(lista, 'w') as f:
        for i, c in CENAS: f.write(f"file '{os.path.basename(nome_video(i, c))}'\n")
    final = os.path.join(VIDEOS, 'portico-completo-todas-as-telas.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy',
                    '-movflags', '+faststart', final], check=True)
    os.remove(lista)
    print('ok:', final, flush=True)
print('fim', flush=True)
