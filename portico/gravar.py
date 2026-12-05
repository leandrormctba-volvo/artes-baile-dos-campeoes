"""Grava a apresentação do pórtico (index.html) num único MP4 de 1664x768, quadro a quadro, com o Chrome sem janela.

Uso:
  python gravar.py            -> grava o vídeo completo (abertura + todas as modalidades)
  python gravar.py --foto     -> só tira fotos de teste (pasta _fotos)

Qualidade: desenha em 2x e reduz (bordas mais lisas), 60 quadros/s, H.264 de alta qualidade.
Precisa: Chrome, ffmpeg e o pacote websocket-client (pip install websocket-client).
"""
import base64, json, os, subprocess, sys, tempfile, threading, time, urllib.request
import websocket

AQUI = os.path.dirname(os.path.abspath(__file__))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
FPS = int(os.environ.get('FPS', 60))
SS = 2                       # supersampling (desenha em 2x)
W, H = 1664, 768
WORKERS = int(os.environ.get('WORKERS', 3))
PARTES = os.path.join(AQUI, '_partes'); FOTOS = os.path.join(AQUI, '_fotos'); VIDEOS = os.path.join(AQUI, 'videos')
for d in (PARTES, FOTOS, VIDEOS): os.makedirs(d, exist_ok=True)
FOTO = '--foto' in sys.argv
PAGINA = 'file:///' + os.path.join(AQUI, 'index.html').replace('\\', '/') + '?gravar'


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
        total = cmd('Runtime.evaluate', expression='TOTAL')['result']['value']
        D = cmd('Runtime.evaluate', expression='D')['result']['value']
        for g in (0.9, 2.0, 5.0, 8.0, D + 0.6, D + 5, 5 * D + 5, 13 * D + 5, total - 0.5):
            cmd('Runtime.evaluate', expression=f'render({g})')
            open(os.path.join(FOTOS, f'g{g:06.1f}.png'), 'wb').write(base64.b64decode(cmd('Page.captureScreenshot', format='png')['data']))
            print('foto', g, flush=True)
    finally:
        ws.close(); chrome.kill()


def parte(k, ini, fim, erros):
    try:
        chrome, ws, cmd = abrir(9400 + k)
        total = cmd('Runtime.evaluate', expression='TOTAL')['result']['value']
        cmd('Runtime.evaluate', expression=f'setFim({total})')
        saida = os.path.join(PARTES, f'parte{k}.mp4')
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-',
                               '-vf', f'scale={W}:{H}:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '6',
                               '-pix_fmt', 'yuv444p', saida], stdin=subprocess.PIPE)
        for i in range(ini, fim):
            cmd('Runtime.evaluate', expression=f'render({i / FPS})')
            ff.stdin.write(base64.b64decode(cmd('Page.captureScreenshot', format='png')['data']))
            if (i - ini) % (FPS * 10) == 0:
                print(f'parte {k}: {(i - ini) * 100 // (fim - ini)}%', flush=True)
        ff.stdin.close(); ff.wait(); ws.close(); chrome.kill()
        print(f'parte {k} pronta', flush=True)
    except Exception as e:
        erros.append(repr(e)); print('ERRO', k, e, flush=True)


if FOTO:
    foto(); sys.exit(0)

# descobre a duração total e divide o trabalho
chrome, ws, cmd = abrir(9399)
TOTAL = cmd('Runtime.evaluate', expression='TOTAL')['result']['value']
ws.close(); chrome.kill()
N = int(os.environ.get('LIMITE', 0)) or int(TOTAL * FPS)
cortes = [N * k // WORKERS for k in range(WORKERS + 1)]
erros = []
th = [threading.Thread(target=parte, args=(k, cortes[k], cortes[k + 1], erros)) for k in range(WORKERS)]
for x in th: x.start()
for x in th: x.join()
if erros: sys.exit('Falhou: ' + '; '.join(erros))

lista = os.path.join(PARTES, 'lista.txt')
with open(lista, 'w') as f:
    for k in range(WORKERS): f.write(f"file 'parte{k}.mp4'\n")
final = os.path.join(VIDEOS, 'portico-melhores-do-ano-2026.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lista,
                '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                '-r', str(FPS), '-movflags', '+faststart', final], check=True)
print('ok:', final, flush=True)
