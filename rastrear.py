"""Conferência offline de vínculos entre unidade e interface."""
import argparse
import csv
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CAMPOS = ["evento", "lote", "linha", "etapa", "serial", "mac"]
OCTETO = "[0-9a-fA-F]{2}"
MAC = re.compile("|".join([
    "[0-9a-fA-F]{12}",
    ":".join([OCTETO] * 6),
    "-".join([OCTETO] * 6),
    r"[0-9a-fA-F]{4}(?:\.[0-9a-fA-F]{4}){2}",
]))


def normalizar_mac(valor):
    valor = valor.strip()
    if not MAC.fullmatch(valor):
        return None
    hexadecimais = re.sub(r"[-:.]", "", valor).upper()
    return ":".join(hexadecimais[i:i+2] for i in range(0, 12, 2))


def carregar(db, caminho):
    db.execute("""CREATE TABLE leituras (
        evento TEXT PRIMARY KEY, lote TEXT NOT NULL, linha TEXT NOT NULL, etapa TEXT NOT NULL,
        serial_original TEXT NOT NULL, mac_original TEXT NOT NULL, serial TEXT NOT NULL, mac TEXT
    )""")
    with caminho.open(encoding="utf-8-sig", newline="") as origem:
        leitor = csv.reader(origem)
        if next(leitor, []) != CAMPOS:
            raise ValueError("Cabeçalho esperado: " + ", ".join(CAMPOS))
        for numero, registro in enumerate(leitor, 2):
            if len(registro) != len(CAMPOS):
                raise ValueError(f"Registro {numero}: quantidade incorreta de campos.")
            evento, lote, linha, etapa, serial, mac = registro
            chaves = [valor.strip() for valor in (evento, lote, linha, etapa)]
            if not all(chaves):
                raise ValueError(f"Registro {numero}: identificação do evento incompleta.")
            try:
                db.execute("INSERT INTO leituras VALUES (?,?,?,?,?,?,?,?)",
                           (*chaves, serial, mac, serial.strip(), normalizar_mac(mac)))
            except sqlite3.IntegrityError as erro:
                raise ValueError(f"Registro {numero}: evento repetido ({evento}).") from erro
    db.executescript((ROOT / "sql/excecoes.sql").read_text(encoding="utf-8"))


def analisar(entrada, saida):
    if entrada.resolve() == saida.resolve() or (saida.exists() and entrada.samefile(saida)):
        raise ValueError("Escolha caminhos diferentes para entrada e relatório.")
    with sqlite3.connect(":memory:") as db:
        carregar(db, entrada)
        total = db.execute("SELECT COUNT(*) FROM leituras").fetchone()[0]
        afetados = db.execute("SELECT COUNT(DISTINCT evento) FROM excecoes").fetchone()[0]
        consulta = db.execute("SELECT * FROM relatorio ORDER BY motivo, evento")
        with saida.open("w", newline="", encoding="utf-8") as destino:
            writer = csv.writer(destino)
            writer.writerow([coluna[0] for coluna in consulta.description])
            writer.writerows(consulta)
        return total, afetados


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path, default=ROOT / "dados/leituras.csv")
    parser.add_argument("--saida", type=Path, default=ROOT / "excecoes.csv")
    args = parser.parse_args()
    try:
        total, afetados = analisar(args.entrada, args.saida)
    except (ValueError, OSError, csv.Error) as erro:
        parser.exit(2, f"Falha na conferência: {erro}\n")
    print(f"{total} eventos lidos. {afetados} para revisão. Relatório: {args.saida}")
