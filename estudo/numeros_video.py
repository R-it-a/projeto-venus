"""Projeto Vênus - os números do vídeo "A virada do ano" e das falas, do jeito mais direto possível.

Uso:
  python -I estudo/numeros_video.py <sim_oficial.parquet> <sinan_oficial.parquet> estudo/numeros_video.json

Entrada: os arquivos oficiais do DATASUS já extraídos por extrai_sim.py e extrai_sinan.py.
Saída: um JSON com todos os números usados no vídeo (relogio_final.py lê esse arquivo).
No fim, o script confere os resultados contra os valores publicados e para com erro se algum mudar.

Regras (as mesmas do estudo):
  Assassinadas  = SIM, sexo feminino, causa básica "agressão" (CID-10 X85 a Y09).
  Agredidas     = SINAN, sexo feminino, sem lesão autoprovocada, notificada no dia da agressão ou no seguinte.
                  (Antes de 2016 a data da agressão é igual à da notificação em ~100% dos casos, por isso
                  o período começa em 2016; e datas desconhecidas aparecem preenchidas como dia 1, por isso
                  só entram notificações feitas até 1 dia depois.)
  Período       = 2016 a 2025 (10 anos, 3.653 dias). 2025 é preliminar (pasta PRELIM do DATASUS).
  Dia qualquer  = total do período ÷ 3.653 dias.
  Relógio       = só registros com hora. Virada = 31/12 das 18h às 23h59 + 1/1 da 0h às 5h59, média das 10 viradas.
                  Noite qualquer = mesmas 12 horas, média de todos os dias do período.
"""
import sys, json
import pandas as pd

SIM_FILE, SINAN_FILE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ANO_FINAL = 2025                                          # 2025 ainda é preliminar nas duas bases
ANOS = range(2016, ANO_FINAL + 1)
N_ANOS = len(ANOS)
N_DIAS = len(pd.date_range("2016-01-01", f"{ANO_FINAL}-12-31"))   # 3.653
HORAS_NOITE = [18, 19, 20, 21, 22, 23, 0, 1, 2, 3, 4, 5]


# ---------------------------------------------------------------- carregar
def carrega_sim(sexo="2"):          # "2" = feminino, "1" = masculino
    d = pd.read_parquet(SIM_FILE, columns=["DTOBITO", "HORAOBITO", "SEXO", "CAUSABAS"])
    d = d[(d.SEXO == sexo) & d.CAUSABAS.str[:3].between("X85", "Y09")]
    data = pd.to_datetime(d.DTOBITO.str.zfill(8), format="%d%m%Y", errors="coerce")
    # hora válida: 4 dígitos HHMM, com HH de 00 a 23 e MM de 00 a 59
    h = d.HORAOBITO.where(d.HORAOBITO.str.fullmatch(r"\d{4}"))
    hora = pd.to_numeric(h.str[:2]); minuto = pd.to_numeric(h.str[2:])
    hora = hora.where(hora.between(0, 23) & minuto.between(0, 59))
    t = pd.DataFrame({"data": data, "hora": hora})
    return t[t.data.dt.year.isin(ANOS)]


def carrega_sinan(sexo="F"):        # "F" = feminino, "M" = masculino
    s = pd.read_parquet(SINAN_FILE, columns=["DT_NOTIFIC", "DT_OCOR", "HORA_OCOR", "CS_SEXO", "LES_AUTOP"])
    s = s[(s.CS_SEXO == sexo) & (s.LES_AUTOP != "1")]
    data = pd.to_datetime(s.DT_OCOR, errors="coerce")
    atraso = (pd.to_datetime(s.DT_NOTIFIC, errors="coerce") - data).dt.days
    # hora válida: "HH:MM" com HH de 00 a 23
    h = s.HORA_OCOR.where(s.HORA_OCOR.str.fullmatch(r"\d{2}:\d{2}"))
    hora = pd.to_numeric(h.str[:2]); hora = hora.where(hora.between(0, 23))
    t = pd.DataFrame({"data": data, "hora": hora, "atraso": atraso})
    t = t[t.data.dt.year.isin(ANOS) & t.atraso.between(0, 1)]
    return t[["data", "hora"]]


# ---------------------------------------------------------------- contas
def pontos_por_bloco(valores):
    """Arredonda médias por hora para pontos inteiros sem mudar o total de cada bloco
    (18h-0h e 0h-6h): arredonda o total do bloco e dá os pontos que sobram às horas
    com a maior parte decimal."""
    out = []
    for bloco in (valores[:6], valores[6:]):
        base = [int(v) for v in bloco]
        faltam = round(sum(bloco)) - sum(base)
        ordem = sorted(range(6), key=lambda i: -(bloco[i] - base[i]))
        for i in ordem[:faltam]: base[i] += 1
        out += base
    return out


def arred(x):
    """Arredondamento escolar (0,5 sobe): 658,5 -> 659."""
    return int(x + 0.5)


def calcula(t):
    dia_mes = t.data.dt.strftime("%d/%m")
    ano = t.data.dt.year
    r = {}
    # dia inteiro, todos os casos (com ou sem hora)
    r["total"] = int(len(t))
    r["por_ano"] = round(len(t) / N_ANOS, 1)
    r["dia_qualquer"] = round(len(t) / N_DIAS, 2)
    r["jan1_total"] = int((dia_mes == "01/01").sum())
    r["jan1_media"] = round(r["jan1_total"] / N_ANOS, 2)
    r["jan1_vezes_dia_qualquer"] = round(r["jan1_media"] / r["dia_qualquer"], 2)
    r["no_video"] = dict(jan1=arred(r["jan1_media"]), dia_qualquer=arred(r["dia_qualquer"]))
    r["top5_datas"] = {k: int(v) for k, v in dia_mes.value_counts().head(5).items()}
    r["ano_a_ano"] = {}
    for y in ANOS:
        cont = dia_mes[ano == y].value_counts()
        dias = len(pd.date_range(f"{y}-01-01", f"{y}-12-31"))
        media = float((ano == y).sum()) / dias
        r["ano_a_ano"][y] = dict(jan1=int(cont.get("01/01", 0)), dia_qualquer=round(media, 1),
                                 vezes=round(float(cont.get("01/01", 0)) / media, 2),
                                 maior_dia=cont.index[0], maior_dia_n=int(cont.iloc[0]))
    r["anos_jan1_acima_da_media"] = int(sum(v["vezes"] > 1 for v in r["ano_a_ano"].values()))
    r["anos_jan1_maior_dia"] = int(sum(v["jan1"] == v["maior_dia_n"] for v in r["ano_a_ano"].values()))
    # relógio: só registros com hora
    com_hora = t.hora.notna()
    r["com_hora_pct"] = round(100 * float(com_hora.mean()), 1)
    r["com_hora_pct_jan1"] = round(100 * float(com_hora[dia_mes == "01/01"].mean()), 1)
    virada = []
    for h in HORAS_NOITE:
        dia = "31/12" if h >= 18 else "01/01"
        virada.append(int(((dia_mes == dia) & (t.hora == h)).sum()))
    comum = [int((t.hora == h).sum()) for h in HORAS_NOITE]
    r["relogio"] = dict(
        horas=HORAS_NOITE,
        virada_soma_periodo=virada,
        virada_por_noite=round(sum(virada) / N_ANOS, 2),
        comum_soma_periodo=comum,
        comum_por_noite=round(sum(comum) / N_DIAS, 2),
        pontos_virada=pontos_por_bloco([v / N_ANOS for v in virada]),
        pontos_comum=pontos_por_bloco([c / N_DIAS for c in comum]),
    )
    return r


R = {"periodo": f"2016-{ANO_FINAL}", "dias": N_DIAS,
     "assassinadas_SIM": calcula(carrega_sim()),
     "agredidas_SINAN": calcula(carrega_sinan()),
     # mesma conta para homens, para comparar
     "homens_assassinados_SIM": calcula(carrega_sim("1")),
     "homens_agredidos_SINAN": calcula(carrega_sinan("M"))}
json.dump(R, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- resumo e conferência
M, A = R["assassinadas_SIM"], R["agredidas_SINAN"]
print(f"ASSASSINADAS (SIM 2016-{ANO_FINAL})")
print(f"  total {M['total']}, {M['por_ano']}/ano, {M['dia_qualquer']}/dia")
print(f"  1º de janeiro: média {M['jan1_media']} ({M['jan1_vezes_dia_qualquer']}x um dia qualquer); top 5: {M['top5_datas']}")
print(f"  1/1 acima de um dia qualquer em {M['anos_jan1_acima_da_media']} de {N_ANOS} anos; maior dia do ano em {M['anos_jan1_maior_dia']}")
print(f"  relógio: virada {sum(M['relogio']['pontos_virada'])} x noite qualquer {sum(M['relogio']['pontos_comum'])}")
print(f"AGREDIDAS (SINAN 2016-{ANO_FINAL})")
print(f"  total {A['total']}, {A['dia_qualquer']}/dia; 1º de janeiro média {A['jan1_media']} ({A['jan1_vezes_dia_qualquer']}x)")
print(f"  top 5: {A['top5_datas']}")
print(f"  1/1 acima de um dia qualquer em {A['anos_jan1_acima_da_media']} de {N_ANOS} anos; maior dia do ano em {A['anos_jan1_maior_dia']}")
print(f"  relógio: virada {sum(A['relogio']['pontos_virada'])} x noite qualquer {sum(A['relogio']['pontos_comum'])}")
HM, HA = R["homens_assassinados_SIM"], R["homens_agredidos_SINAN"]
for nome, r in (("HOMENS ASSASSINADOS (SIM)", HM), ("HOMENS AGREDIDOS (SINAN)", HA)):
    print(f"{nome}: total {r['total']}, {r['dia_qualquer']}/dia; 1º de janeiro média {r['jan1_media']} ({r['jan1_vezes_dia_qualquer']}x); top 3: {dict(list(r['top5_datas'].items())[:3])}")

# valores publicados no vídeo e nas falas; se algum mudar, o script para
PUBLICADO = [
    ("assassinadas total", M["total"], 40059),
    ("assassinadas por ano", arred(M["por_ano"]), 4006),
    ("assassinadas dia qualquer", M["no_video"]["dia_qualquer"], 11),
    ("assassinadas 1/1", M["no_video"]["jan1"], 20),
    ("assassinadas: 1/1 é a data com mais casos", list(M["top5_datas"])[0], "01/01"),
    ("assassinadas: 1/1 acima da média em todos os anos", M["anos_jan1_acima_da_media"], 10),
    ("assassinadas relógio virada", sum(M["relogio"]["pontos_virada"]), 10),
    ("assassinadas relógio noite qualquer", sum(M["relogio"]["pontos_comum"]), 5),
    ("agredidas dia qualquer", A["no_video"]["dia_qualquer"], 375),
    ("agredidas 1/1", A["no_video"]["jan1"], 659),
    ("agredidas: 1/1 é a data com mais casos", list(A["top5_datas"])[0], "01/01"),
    ("agredidas: 1/1 acima da média em todos os anos", A["anos_jan1_acima_da_media"], 10),
    ("agredidas relógio virada", sum(A["relogio"]["pontos_virada"]), 230),
    ("agredidas relógio noite qualquer", sum(A["relogio"]["pontos_comum"]), 119),
    # homens, citados no resumo
    ("homens assassinados total", HM["total"], 440128),
    ("homens assassinados 1/1", HM["jan1_media"], 208.0),
    ("homens assassinados dia qualquer", round(HM["dia_qualquer"], 1), 120.5),
    ("homens assassinados: 1/1 acima da média em todos os anos", HM["anos_jan1_acima_da_media"], 10),
    ("homens agredidos total", HA["total"], 590793),
    ("homens agredidos 1/1", HA["jan1_media"], 260.4),
    ("homens agredidos dia qualquer", round(HA["dia_qualquer"], 1), 161.7),
    ("homens agredidos: 1/1 acima da média em todos os anos", HA["anos_jan1_acima_da_media"], 10),
]
erros = [(n, v, e) for n, v, e in PUBLICADO if v != e]
for n, v, e in erros: print(f"  DIFERENTE: {n}: calculado {v}, publicado {e}")
if erros: sys.exit(1)
print(f"OK: os {len(PUBLICADO)} valores publicados conferem.")
