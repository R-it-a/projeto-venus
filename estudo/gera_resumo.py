"""Projeto Vênus — resumo de 2 páginas do vídeo "A virada do ano" (HTML para imprimir em PDF).
Uso: python -I estudo/gera_resumo.py estudo/numeros_video.json <saida.html>
Todos os números vêm de numeros_video.json (gerado por estudo/numeros_video.py)."""
import sys, json, html
R = json.load(open(sys.argv[1], encoding="utf-8"))
M, A = R["assassinadas_SIM"], R["agredidas_SINAN"]
HM, HA = R["homens_assassinados_SIM"], R["homens_agredidos_SINAN"]
ND, NA = R["dias"], len(M["ano_a_ano"])

def n(x, d=0): return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
def por_hora(r):
    rl = r["relogio"]
    return [v / NA for v in rl["virada_soma_periodo"]], [c / ND for c in rl["comum_soma_periodo"]]
mv, mc = por_hora(M); av, ac = por_hora(A)

RED, YEL, GRY, INK = "#d6334f", "#c98a00", "#a49ca0", "#222"
def barras(titulo, a, b, cor, casas):
    hrs = ["18h", "19h", "20h", "21h", "22h", "23h", "0h", "1h", "2h", "3h", "4h", "5h"]
    W, H, L, B, T = 640, 158, 40, 26, 42; mx = max(a + b) * 1.22; bw = (W - L - 10) / 12
    s = [f'<svg viewBox="0 0 {W} {H}" class="chart"><text x="{L}" y="15" class="ct">{html.escape(titulo)}</text>']
    for i in range(12):
        x = L + i * bw
        for j, (v, c) in enumerate(((a[i], cor), (b[i], GRY))):
            h = (H - B - T) * v / mx; xx = x + bw * (0.1 + 0.41 * j)
            s.append(f'<rect x="{xx:.1f}" y="{H-B-h:.1f}" width="{bw*0.38:.1f}" height="{h:.1f}" fill="{c}"/>')
            s.append(f'<text x="{xx+bw*0.19:.1f}" y="{H-B-h-3:.1f}" class="vl" text-anchor="middle">{n(v, casas)}</text>')
        s.append(f'<text x="{x+bw/2:.1f}" y="{H-B+15}" class="ax" text-anchor="middle">{hrs[i]}</text>')
    s.append(f'<line x1="{L}" x2="{W-10}" y1="{H-B}" y2="{H-B}" stroke="#bbb"/>')
    s.append(f'<line x1="{L+6*bw:.1f}" x2="{L+6*bw:.1f}" y1="{T-12}" y2="{H-B}" stroke="{INK}" stroke-dasharray="3 3"/><text x="{L+6*bw+4:.1f}" y="{T-4}" class="ax">meia-noite</text>')
    s.append(f'<rect x="{L}" y="23" width="10" height="10" fill="{cor}"/><text x="{L+14}" y="32" class="ax">virada do ano</text>'
             f'<rect x="{L+120}" y="23" width="10" height="10" fill="{GRY}"/><text x="{L+134}" y="32" class="ax">noite qualquer</text>')
    return "".join(s) + "</svg>"

def ano_a_ano():
    linhas = []
    for y in M["ano_a_ano"]:
        m, a = M["ano_a_ano"][y], A["ano_a_ano"][y]
        def cel(r): return (f"<td>{n(r['jan1'])}</td><td>{n(r['dia_qualquer'], 1)}</td>"
                            f"<td>{n(r['vezes'], 2)}×{' ★' if r['jan1'] == r['maior_dia_n'] else ''}</td>")
        linhas.append(f"<tr><td>{y}{'*' if y == '2025' else ''}</td>{cel(m)}{cel(a)}</tr>")
    return "".join(linhas)

antes = lambda v: sum(v[:6]); depois = lambda v: sum(v[6:])
AUDITORIA = sys.argv[3] if len(sys.argv) > 3 else ""

doc = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Projeto Vênus — A virada do ano</title>
<style>
@page {{ size: A4; margin: 11mm 15mm; }}
body {{ font: 9.3pt/1.34 "Segoe UI", Arial, sans-serif; color: {INK}; margin: 0; }}
h1 {{ font: bold 19pt Georgia, serif; margin: 0 0 1mm; }} h2 {{ font: bold 11.5pt Georgia, serif; margin: 3.4mm 0 1.2mm; color: #6b1d2c; }}
.sub {{ color: #666; margin-bottom: 2.5mm; }} p {{ margin: 0 0 1.6mm; }} ul {{ margin: 0 0 1.6mm; padding-left: 4.5mm; }} li {{ margin-bottom: .8mm; }}
table {{ border-collapse: collapse; width: 100%; margin: 1mm 0 1.5mm; }} td, th {{ border-bottom: 1px solid #e3dde0; padding: .7mm 1.6mm; text-align: right; }}
th {{ background: #f6f1f3; font-weight: 600; }} td:first-child, th:first-child {{ text-align: left; }}
.big td {{ font-size: 10.5pt; }} .r {{ color: {RED}; font-weight: 700; }}
.chart {{ width: 100%; height: auto; margin: .5mm 0; }} .ct {{ font: 600 13px "Segoe UI"; }} .ax {{ font: 11px "Segoe UI"; fill: #555; }} .vl {{ font: 9.5px "Segoe UI"; fill: #444; }}
.p2 {{ font-size: 8.9pt; line-height: 1.32; }} .p2 h2 {{ margin: 2.8mm 0 1mm; }} .p2 td, .p2 th {{ padding: .55mm 1.6mm; }}
.nota {{ color: #666; font-size: 8.4pt; }} .pb {{ page-break-before: always; }}
.box {{ background: #f8f4f5; border-left: 3px solid {RED}; padding: 1.8mm 3mm; margin: 1.5mm 0; }}
</style></head><body>
<h1>Projeto Vênus — A virada do ano</h1>
<div class="sub">Resumo dos achados do vídeo · análise: Rita Farias · dados: Ministério da Saúde (SIM e SINAN/DATASUS), 2016 a 2025</div>

<h2>Os números do vídeo</h2>
<table class="big"><tr><th>Média por dia, 2016–2025</th><th>1º de janeiro</th><th>Dia qualquer</th><th>1º jan ÷ dia qualquer</th></tr>
<tr><td>Mulheres assassinadas (SIM)</td><td class="r">{M['no_video']['jan1']} <span class="nota">({n(M['jan1_media'], 1)})</span></td><td class="r">{M['no_video']['dia_qualquer']} <span class="nota">({n(M['dia_qualquer'], 2)})</span></td><td>{n(M['jan1_vezes_dia_qualquer'], 2)}×</td></tr>
<tr><td>Mulheres agredidas (SINAN)</td><td class="r">{A['no_video']['jan1']} <span class="nota">({n(A['jan1_media'], 1)})</span></td><td class="r">{A['no_video']['dia_qualquer']} <span class="nota">({n(A['dia_qualquer'], 2)})</span></td><td>{n(A['jan1_vezes_dia_qualquer'], 2)}×</td></tr></table>
<ul>
<li>No período houve <b>{n(M['total'])}</b> mulheres mortas por agressão (cerca de {n(M['por_ano'])} por ano) e <b>{n(A['total'])}</b> notificações de agressão a mulheres que entram no critério abaixo.</li>
<li>Somando os 10 anos, o <b>1º de janeiro é a data do calendário com mais casos</b> nas duas bases: {n(M['top5_datas']['01/01'])} mortes (o Natal vem depois, com {n(M['top5_datas']['25/12'])}) e {n(A['top5_datas']['01/01'])} agressões (Natal: {n(A['top5_datas']['25/12'])}).</li>
<li>O 1º de janeiro ficou acima de um dia médio do mesmo ano em <b>{M['anos_jan1_acima_da_media']} de {NA} anos</b> nas mortes e em {A['anos_jan1_acima_da_media']} de {NA} nas agressões. Mas foi o dia com mais mortes do ano só em <b>{M['anos_jan1_maior_dia']}</b> anos (nas agressões, em {A['anos_jan1_maior_dia']}). O "mais do que qualquer outro dia" vale para a <b>média</b> do período, não para todo ano.</li>
</ul>

<h2>Os relógios: a noite da virada × uma noite qualquer</h2>
<p>Média por noite, das 18h às 6h, só com registros que têm hora ({n(M['com_hora_pct'], 1)}% das mortes e {n(A['com_hora_pct'], 1)}% das agressões). Virada = 31/12 das 18h às 23h59 + 1/1 da 0h às 5h59, média das 10 viradas. Noite qualquer = mesmas horas, média das {n(ND)} noites.</p>
{barras("Mulheres agredidas por hora (média por noite)", av, ac, YEL, 0)}
{barras("Mulheres assassinadas por hora (média por noite)", mv, mc, RED, 1)}
<div class="box">Antes da meia-noite a virada se parece com uma noite qualquer ({n(antes(av), 0)} × {n(antes(ac), 0)} agressões). <b>Depois da meia-noite as agressões são cerca de {n(depois(av) / depois(ac), 0)} vezes as de uma madrugada comum</b> ({n(depois(av), 0)} × {n(depois(ac), 0)}). Nas mortes: {n(depois(mv), 1)} × {n(depois(mc), 1)} depois da meia-noite.</div>

<h2>E os homens?</h2>
<table><tr><th>Média por dia, 2016–2025</th><th>1º de janeiro</th><th>Dia qualquer</th><th>1º jan ÷ dia qualquer</th></tr>
<tr><td>Mortes por agressão – mulheres</td><td>{n(M['jan1_media'], 1)}</td><td>{n(M['dia_qualquer'], 1)}</td><td><b>{n(M['jan1_vezes_dia_qualquer'], 2)}×</b></td></tr>
<tr><td>Mortes por agressão – homens</td><td>{n(HM['jan1_media'], 1)}</td><td>{n(HM['dia_qualquer'], 1)}</td><td><b>{n(HM['jan1_vezes_dia_qualquer'], 2)}×</b></td></tr>
<tr><td>Agressões notificadas – mulheres</td><td>{n(A['jan1_media'], 1)}</td><td>{n(A['dia_qualquer'], 1)}</td><td><b>{n(A['jan1_vezes_dia_qualquer'], 2)}×</b></td></tr>
<tr><td>Agressões notificadas – homens</td><td>{n(HA['jan1_media'], 1)}</td><td>{n(HA['dia_qualquer'], 1)}</td><td><b>{n(HA['jan1_vezes_dia_qualquer'], 2)}×</b></td></tr></table>
<ul>
<li><b>O pico do 1º de janeiro acontece com homens também.</b> Nas mortes o salto é parecido (+{n(100 * (M['jan1_vezes_dia_qualquer'] - 1))}% mulheres, +{n(100 * (HM['jan1_vezes_dia_qualquer'] - 1))}% homens); para os dois, o 1º de janeiro é a data com mais casos. É um dia de mais violência em geral.</li>
<li><b>Homens morrem cerca de {n(HM['total'] / M['total'], 0)} vezes mais por agressão.</b> Já nas agressões atendidas em serviços de saúde, <b>as mulheres são {n(A['total'] / HA['total'], 1)} vezes mais vítimas</b>, e o salto do 1º de janeiro é maior para elas (+{n(100 * (A['jan1_vezes_dia_qualquer'] - 1))}% × +{n(100 * (HA['jan1_vezes_dia_qualquer'] - 1))}%).</li>
</ul>
<div class="pb"></div><div class="p2">
<h2>Ano a ano: 1º de janeiro × dia médio do ano</h2>
<table><tr><th rowspan="2">Ano</th><th colspan="3">Assassinadas (SIM)</th><th colspan="3">Agredidas (SINAN)</th></tr>
<tr><th>1º jan</th><th>dia médio</th><th>razão</th><th>1º jan</th><th>dia médio</th><th>razão</th></tr>{ano_a_ano()}</table>
<p class="nota">★ = o 1º de janeiro foi a data com mais casos naquele ano. * 2025 é preliminar. As agressões notificadas crescem ao longo dos anos ({n(A['ano_a_ano']['2016']['dia_qualquer'], 0)}/dia em 2016 → {n(A['ano_a_ano']['2025']['dia_qualquer'], 0)}/dia em 2025), em parte por mais notificação; por isso a comparação é sempre com o mesmo ano.</p>

<h2>Como foi feito</h2>
<ul>
<li><b>Assassinadas:</b> SIM (declarações de óbito), sexo feminino, causa básica "agressão" (CID-10 X85 a Y09). Inclui todos os homicídios de mulheres, não só os classificados como feminicídio. Hora = hora do óbito.</li>
<li><b>Agredidas:</b> SINAN (notificações de violência atendida em serviços de saúde), sexo feminino, sem lesão autoprovocada, com a agressão notificada no mesmo dia ou no seguinte ({n(62.4, 1)}% das notificações do período). Antes de 2016 a data da agressão é igual à da notificação em quase 100% dos casos, por isso o período começa em 2016; e datas desconhecidas aparecem preenchidas como dia 1, por isso só entram notificações rápidas. Hora = hora da agressão.</li>
<li><b>Arquivos:</b> FTP do DATASUS: SIM <code>DOEXTyy.dbc</code> (2025 da pasta PRELIM) e SINAN <code>VIOLBRyy.dbc</code> (FINAIS até 2024; 2025 da pasta PRELIM).</li>
<li><b>Código:</b> <code>estudo/numeros_video.py</code> calcula tudo e para com erro se algum número publicado mudar; <code>relogio_final.py</code> faz o vídeo lendo só esse resultado.</li>
</ul>

<h2>Revisão independente</h2>
{AUDITORIA}

<h2>Ressalvas</h2>
<ul>
<li><b>2025 é preliminar</b> nas duas bases e ainda pode subir.</li>
<li><b>31/12/2025 está um pouco incompleto nas agressões:</b> parte dos casos é notificada no dia seguinte (11% a 19% nos anos anteriores) e o arquivo de 2026 ainda não existe: faltam cerca de 68 casos. Isso diminui a virada; não a aumenta.</li>
<li><b>O relógio só tem registros com hora.</b> Os pontos do relógio são arredondados por bloco (18h–0h e 0h–6h) e, dentro de cada hora, distribuídos por igual (não é o minuto exato). O quadro final conta todos os casos, com ou sem hora.</li>
<li><b>SINAN mede violência que chegou a um serviço de saúde,</b> não toda a violência. Muitas agressões não são notificadas.</li>
<li><b>Arredondamentos:</b> 659 vem de 658,5; 20 de 19,6; 375 de 375,1; 11 de 10,97.</li>
</ul>

<h2>Para falar na TV</h2>
<ul>
<li>"Entre 2016 e 2025, em média, {M['no_video']['jan1']} mulheres foram assassinadas no 1º de janeiro, quase o dobro de um dia comum ({M['no_video']['dia_qualquer']})."</li>
<li>"Foram {n(M['total'])} mulheres mortas por agressão em 10 anos, cerca de {n(round(M['por_ano'], -2))} por ano, {M['no_video']['dia_qualquer']} por dia." (todos os homicídios de mulheres)</li>
<li>"No 1º de janeiro, {A['no_video']['jan1']} mulheres são atendidas por agressão, contra {A['no_video']['dia_qualquer']} num dia comum: cerca de {n(100 * (A['jan1_vezes_dia_qualquer'] - 1))}% a mais."</li>
<li>"Na madrugada da virada, as agressões são cerca de {n(depois(av) / depois(ac), 0)} vezes as de uma madrugada comum."</li>
<li><b>Evitar:</b> "todo ano o 1º de janeiro é o pior dia" (só na média); "o dobro" para agressões (é +{n(100 * (A['jan1_vezes_dia_qualquer'] - 1))}%); "feminicídio" para o total do SIM; dizer que o pico do 1º de janeiro é só contra mulheres (nas mortes, homens têm salto parecido); "hora da agressão" para mortes (é a hora do óbito).</li>
</ul>
</div></body></html>"""
open(sys.argv[2], "w", encoding="utf-8").write(doc)
print("ok", sys.argv[2])
