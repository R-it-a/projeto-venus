"""Projeto Vênus — vídeo "A virada do ano" (versão final).

Uso:
  python -I relogio_final.py estudo/numeros_video.json virada_final_stories.mp4          # vídeo (Stories, 9:16)
  python -I relogio_final.py estudo/numeros_video.json <pasta_png> --frames               # alguns quadros de teste

Todos os números vêm de estudo/numeros_video.json (gerado por estudo/numeros_video.py), média de 2016 a 2025 (2025 preliminar):
- Vermelho: mulheres assassinadas (SIM, CID-10 X85-Y09), hora do óbito. 1 ponto = 1 mulher, média por noite.
- Amarelo: mulheres agredidas atendidas na saúde (SINAN, sem lesão autoprovocada, notificada no dia ou no seguinte),
  hora da agressão. 1 ponto = 1 mulher, média por noite. Alguns pontos amarelos ficam vermelhos: recurso visual.
- Em cima: 31/12 18h a 1/1 6h. Embaixo: as mesmas horas, média de todos os dias. Só registros com hora (não aparece no vídeo; está no relatório).
- Dentro de cada hora os pontos são distribuídos por igual (não é o minuto exato).
- Quadro final: média por dia (dia inteiro, com ou sem hora) no 1º de janeiro e num dia qualquer.
"""
import sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

NUM, OUT = sys.argv[1], sys.argv[2]
FRAMES_ONLY = "--frames" in sys.argv
R = json.load(open(NUM, encoding="utf-8"))
M, A = R["assassinadas_SIM"], R["agredidas_SINAN"]
HOURS = M["relogio"]["horas"]                       # 18..23, 0..5
RED_A, RED_B = M["relogio"]["pontos_virada"], M["relogio"]["pontos_comum"]
YEL_A, YEL_B = A["relogio"]["pontos_virada"], A["relogio"]["pontos_comum"]
FIN = dict(jan_m=M["no_video"]["jan1"], jan_a=A["no_video"]["jan1"], dia_m=M["no_video"]["dia_qualquer"], dia_a=A["no_video"]["dia_qualquer"])
print("vermelho virada/comum:", RED_A, sum(RED_A), "|", RED_B, sum(RED_B))
print("amarelo virada/comum:", YEL_A, sum(YEL_A), "|", YEL_B, sum(YEL_B))

# ---------------- visual ----------------
W, H, SS, FPS = 1080, 1920, 2, 30
BG = (12, 8, 10); INK = (246, 238, 241); MUTED = (208, 198, 202); DIAL = (92, 78, 84)
RED = (255, 58, 98); YEL = (255, 196, 64); ROSE = (244, 176, 190)
F = "C:/Windows/Fonts/"
def font(name, size): return ImageFont.truetype(F + name, size * SS)
f_title = font("georgia.ttf", 60); f_q = font("georgia.ttf", 50); f_lab = font("georgiai.ttf", 38); f_labA = font("georgiab.ttf", 54)
f_small = font("segoeui.ttf", 26); f_num = font("georgia.ttf", 17); f_end = font("segoeui.ttf", 36)
f_src = font("segoeui.ttf", 21); f_exp = font("georgia.ttf", 46)
# área segura do Stories: conteúdo entre y=250 e y=1584
R0 = 128; COLS, GAP0, ROWSTEP, DOT = 8, 11, 8.6, 3.1    # pontos amarelos por fora do mostrador
RED_R = 8.5
CLOCK_A = (540, 600); CLOCK_B = (540, 1170)
L = dict(labA=286, subA=350, div=812, labB=852, subB=916, foot1=1496, foot2=1528)

def pol(c, r, h):
    a = (h % 12) / 12 * 2 * math.pi
    return c[0] + r * math.sin(a), c[1] - r * math.cos(a)
def yel_pos(c, h, i):
    row, col = divmod(i, COLS)
    return pol(c, R0 + GAP0 + row * ROWSTEP, h + (col + 0.5) / COLS)
def S(v): return v * SS
def text_c(d, y, txt, f, fill, x=540):
    tw = d.textlength(txt, font=f); d.text((S(x) - tw / 2, S(y)), txt, font=f, fill=fill)
def text_rich(d, y, parts, f):
    tw = sum(d.textlength(t, font=f) for t, _ in parts); x = S(540) - tw / 2
    for t, c in parts: d.text((x, S(y)), t, font=f, fill=c); x += d.textlength(t, font=f)
def blend(c, a): return tuple(int(BG[k] + (c[k] - BG[k]) * a) for k in range(3))
def tag(d): pass  # sem o nome do projeto no topo
def blank():
    im = Image.new("RGB", (S(W), S(H)), BG); d = ImageDraw.Draw(im); tag(d); return im, d
def draw_dial(d, c):   # relógio comum: 1 a 12
    d.ellipse([S(c[0] - R0), S(c[1] - R0), S(c[0] + R0), S(c[1] + R0)], outline=DIAL, width=S(3))
    for m in range(60):
        big = m % 5 == 0
        x1, y1 = pol(c, R0 - (9 if big else 4), m / 5); x2, y2 = pol(c, R0, m / 5)
        d.line([S(x1), S(y1), S(x2), S(y2)], fill=MUTED if big else DIAL, width=S(3 if big else 1))
    for n in range(1, 13):
        x, y = pol(c, R0 - 22, n); tw = d.textlength(str(n), font=f_num)
        d.text((S(x) - tw / 2, S(y) - S(11)), str(n), font=f_num, fill=MUTED)
def dot(d, x, y, r, fill, outline=None):
    d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], fill=fill, outline=outline, width=S(2) if outline else 0)

base = Image.new("RGB", (S(W), S(H)), BG); bd = ImageDraw.Draw(base)
tag(bd); draw_dial(bd, CLOCK_A); draw_dial(bd, CLOCK_B)
text_c(bd, L["labA"], "A virada do ano", f_labA, INK)
text_c(bd, L["subA"], "31 de dezembro para 1º de janeiro", f_small, MUTED)
bd.line([S(140), S(L["div"]), S(940), S(L["div"])], fill=DIAL, width=S(2))
text_c(bd, L["labB"], "Uma noite qualquer", f_labA, INK)
text_c(bd, L["subB"], "média de todas as noites do ano", f_small, MUTED)
text_c(bd, L["foot1"], "Dados: SIM e SINAN/DATASUS, Ministério da Saúde", f_src, MUTED)
text_c(bd, L["foot2"], "Análise: Rita Farias", f_src, MUTED)

# ---------------- linha do tempo ----------------
T_HOOK, T_EXP, T_PAUSE, T_SWEEP, T_HOLD, T_FIN, T_HELP = 8.0, 12.0, 0.8, 18.0, 4.0, 9.0, 7.0
H0 = 0.0  # a animação começa às 18h
T1 = T_HOOK + T_EXP; T2 = T1 + T_PAUSE; T3 = T2 + T_SWEEP; T4 = T3 + T_HOLD; T5 = T4 + T_FIN
N = int((T5 + T_HELP) * FPS)
def el_at(t): return float(np.interp(t, [T1, T2, T3], [H0, H0, 12.0]))
TURN = 0.45  # horas entre o ponto aparecer amarelo e ficar vermelho
def events(clock, reds, yels):  # (aparece, relógio, hora, índice, vira_vermelho_em ou None)
    ev = []
    for k, h in enumerate(HOURS):
        ny, nr = yels[k], reds[k]
        turn = {int((j + 0.5) * ny / nr) for j in range(nr)} if nr else set()
        for i in range(ny):
            e = k + (i + 0.5) / max(ny, 1)
            ev.append((e, clock, h, i, min(e + TURN, 11.9) if i in turn else None))
    return ev
EV = events(CLOCK_A, RED_A, YEL_A) + events(CLOCK_B, RED_B, YEL_B)
GLOW = 0.55  # intensidade do halo dos pontos da virada
def fade_in(t, t0, dur=0.7): return max(0.0, min(1.0, (t - t0) / dur))
def frame(fi):
    t = fi / FPS
    if t < T_HOOK:   # tela 1
        im, d = blank(); out_a = min(1, (T_HOOK - t) / 0.5)
        text_c(d, 600, "O ano está acabando.", f_title, blend(INK, fade_in(t, 0, 0.6) * out_a))
        a = fade_in(t, 1.6, 0.8) * out_a
        text_rich(d, 740, [("Você sabia que no ", blend(INK, a)), ("1º de janeiro", blend(RED, a))], f_q)
        for i, (txt, c) in enumerate((("", INK), ("mais mulheres são", INK), ("assassinadas e agredidas", RED),
                                      ("do que em qualquer", INK), ("outro dia do ano?", INK))):
            text_c(d, 740 + i * 64, txt, f_q, blend(c, a))
        text_c(d, 1110, "Média de casos entre 2016 e 2025 · dados do Ministério da Saúde.", f_small, blend(MUTED, fade_in(t, 3.2, 0.8) * out_a))
        return im
    if t < T1:      # tela 2
        im, d = blank(); te = t - T_HOOK; out_a = min(1, (T_EXP - te) / 0.6)
        if te < 4.0:   # tela 2: os relógios
            a1 = fade_in(te, 0.2) * min(1, (4.0 - te) / 0.5)
            text_c(d, 700, "A seguir, dois relógios.", f_exp, blend(INK, a1))
            a1b = fade_in(te, 1.0) * min(1, (4.0 - te) / 0.5)
            text_rich(d, 800, [("Em cima, ", blend(INK, a1b)), ("a virada do ano.", blend(INK, a1b))], f_exp)
            text_c(d, 870, "Embaixo, uma noite qualquer.", f_exp, blend(INK, a1b))
            return im
        te -= 4.0        # tela 3: a legenda
        a2 = fade_in(te, 0.2) * out_a; dot(d, 540, 772, 9, blend(YEL, a2))
        text_rich(d, 800, [("Os pontos ", blend(INK, a2)), ("amarelos", blend(YEL, a2)), (" são", blend(INK, a2))], f_exp)
        text_c(d, 860, "mulheres agredidas.", f_exp, blend(INK, a2))
        a3 = fade_in(te, 2.2) * out_a; dot(d, 540, 972, 14, blend(RED, a3), blend(INK, a3))
        text_rich(d, 1004, [("Os pontos ", blend(INK, a3)), ("vermelhos", blend(RED, a3)), (" são", blend(INK, a3))], f_exp)
        text_c(d, 1064, "mulheres assassinadas.", f_exp, blend(INK, a3))
        text_c(d, 1220, "Respire fundo.", f_exp, blend(ROSE, fade_in(te, 4.6) * out_a))
        return im
    if T4 <= t < T5:   # contagem final
        im, d = blank(); tf = t - T4; out_a = min(1, (T_FIN - tf) / 0.5)
        a1 = fade_in(tf, 0.0, 0.8) * out_a
        text_c(d, 560, "Em média, no 1º de janeiro,", f_exp, blend(INK, a1))
        text_rich(d, 640, [(str(FIN["jan_m"]), blend(RED, a1)), (" mulheres são ", blend(INK, a1)), ("assassinadas", blend(RED, a1))], f_exp)
        text_rich(d, 710, [("e ", blend(INK, a1)), (str(FIN["jan_a"]), blend(RED, a1)), (" são ", blend(INK, a1)), ("agredidas", blend(RED, a1)), (".", blend(INK, a1))], f_exp)
        a2 = fade_in(tf, 2.5, 0.8) * out_a
        text_c(d, 870, "Num dia qualquer, em média,", f_exp, blend(INK, a2))
        text_rich(d, 950, [(str(FIN["dia_m"]), blend(RED, a2)), (" são ", blend(INK, a2)), ("assassinadas", blend(RED, a2))], f_exp)
        text_rich(d, 1020, [("e ", blend(INK, a2)), (str(FIN["dia_a"]), blend(RED, a2)), (" são ", blend(INK, a2)), ("agredidas", blend(RED, a2)), (".", blend(INK, a2))], f_exp)
        text_c(d, 1180, "Média de 2016 a 2025 · análise: Rita Farias", f_small, blend(MUTED, fade_in(tf, 4.0, 0.8) * out_a))
        return im
    if t >= T5:     # ajuda
        im, d = blank(); a = min(1, (t - T5) / 0.8)
        text_c(d, 520, "Você não está sozinha.", f_exp, blend(ROSE, a))
        text_c(d, 640, "Procure ajuda:", f_end, blend(INK, a))
        text_c(d, 740, "Ligue 180", f_title, blend(ROSE, a))
        text_c(d, 830, "Central de Atendimento à Mulher", f_end, blend(INK, a))
        text_c(d, 878, "gratuito · 24 horas · sigiloso", f_end, blend(MUTED, a))
        text_c(d, 990, "WhatsApp: (61) 99610-0180", f_q, blend(INK, a))
        text_c(d, 1070, "Emergência: 190", f_q, blend(INK, a))
        return im
    im = base.copy(); fade = min(1, (t - T1) / 0.6)
    if fade < 1: im = Image.blend(Image.new("RGB", im.size, BG), im, fade)
    d = ImageDraw.Draw(im); el = el_at(t); hold = t >= T3; cur = min(int(el), 11)
    # halo suave só nos pontos da virada
    RG = 235; ox, oy = CLOCK_A[0] - RG, CLOCK_A[1] - RG
    gl = Image.new("RGB", (S(2 * RG), S(2 * RG)), (0, 0, 0)); gd = ImageDraw.Draw(gl)
    for e, c, h, i, tr in EV:
        if c != CLOCK_A or e > el: continue
        x, y = yel_pos(c, h, i)
        if tr is not None and el >= tr: dot(gd, x - ox, y - oy, RED_R * 1.4, RED)
        else: dot(gd, x - ox, y - oy, DOT * 1.9, YEL)
    gl = gl.filter(ImageFilter.GaussianBlur(S(6))).point(lambda v: int(v * GLOW))
    reg = im.crop((S(ox), S(oy), S(ox) + gl.width, S(oy) + gl.height))
    im.paste(ImageChops.add(reg, gl), (S(ox), S(oy)))
    reds_now = []
    for e, c, h, i, tr in EV:
        if e > el: continue
        x, y = yel_pos(c, h, i)
        if tr is not None and el >= tr: reds_now.append((x, y, tr)); continue
        if not hold and HOURS.index(h) == cur:
            a = min(1, (el - e) / 0.25); dot(d, x, y, DOT * 1.3 * (0.6 + 0.4 * a), YEL)
        else: dot(d, x, y, DOT, YEL if (hold or c == CLOCK_A) else blend(YEL, 0.8))
    for x, y, tr in reds_now:
        a = 1 if hold else min(1, (el - tr) / 0.2)
        dot(d, x, y, RED_R * (1 + 0.7 * (1 - a)), RED, INK)
    clock = 18 + el
    for c in (CLOCK_A, CLOCK_B):
        hx, hy = pol(c, R0 * 0.50, clock); d.line([S(c[0]), S(c[1]), S(hx), S(hy)], fill=INK, width=S(5))
        mx, my = pol(c, R0 * 0.74, (clock % 1) * 12); d.line([S(c[0]), S(c[1]), S(mx), S(my)], fill=INK, width=S(2))
        dot(d, c[0], c[1], 5, INK)
    return im

def out(im): return im.resize((W, H), Image.LANCZOS)
if FRAMES_ONLY:
    for sec in [5.0, T2 + 11, T3 + 2, T4 + 6]:
        out(frame(int(sec * FPS))).save(f"{OUT}/final_{sec:05.1f}.png")
    print("total", N / FPS)
else:
    import imageio_ffmpeg
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for fi in range(N): p.stdin.write(out(frame(fi)).tobytes())
    p.stdin.close(); p.wait(); print("ok", OUT, N, "quadros", f"{N / FPS:.1f}s")
