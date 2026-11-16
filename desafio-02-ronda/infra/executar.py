"""Executa e registra a estratégia com a mesma interface nos dois modos."""
import argparse
import importlib.util
import json
from pathlib import Path
import signal

from infra.grade import BASE, INSPECAO_S, LIMITE_MOVIMENTOS, LIMITE_S, Mapa, vizinha


class Grade:
    def __init__(self):
        self.t = 0.0

    def iniciar(self):
        pass

    def tempo(self):
        return self.t

    def deslocar(self, destino, direcao):
        self.t += 1.0

    def aguardar(self, segundos):
        self.t += segundos

    def parar(self):
        pass


def carregar(caminho):
    spec = importlib.util.spec_from_file_location("estrategia", caminho)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Gerenciador()


def executar(mapa, gerenciador, motor, modo):
    celula, rumo = BASE, "L"
    inspecionadas, eventos = set(), []
    status, detalhe, passos, tempo = "interrompido", None, 0, 0.0
    try:
        motor.iniciar()
        for _ in range(2 * LIMITE_MOVIMENTOS + 5):
            tempo = round(motor.tempo(), 3)
            if passos >= LIMITE_MOVIMENTOS or (modo == "gazebo" and tempo >= LIMITE_S):
                status = "limite_da_missao"
                break
            obs = mapa.observar(celula, rumo, inspecionadas)
            acao = gerenciador.decidir(obs.copy() | {
                "saidas": obs["saidas"][:], "inspecionadas": obs["inspecionadas"][:],
            })
            eventos.append({"observacao": obs, "acao": repr(acao), "t": tempo})
            print(f"{celula} | saídas={obs['saidas']} | estação={obs['estacao']} | {acao!r}", flush=True)
            if acao == "PARAR":
                status = "parada_sem_concluir"
                break
            if acao == "ENCERRAR":
                status = "sucesso" if celula == BASE and inspecionadas == {"A", "B"} else "encerramento_invalido"
                break
            if acao == "INSPECIONAR":
                estacao = obs["estacao"]
                if estacao is None or estacao in inspecionadas:
                    status = "inspecao_invalida"
                    break
                motor.aguardar(INSPECAO_S)
                inspecionadas.add(estacao)
                continue
            if acao not in obs["saidas"]:
                status = "acao_invalida"
                break
            destino = vizinha(celula, acao)
            motor.deslocar(destino, acao)
            celula, rumo = destino, acao
            passos += 1
        else:
            status = "limite_da_missao"
    except KeyboardInterrupt:
        detalhe = "Interrompido pelo operador."
    except Exception as exc:
        status, detalhe = "erro", str(exc)
    finally:
        motor.parar()
    return {"status": status, "modo": modo, "passos": passos, "tempo_s": tempo,
            "celula_final": celula, "inspecionadas": sorted(inspecionadas),
            "detalhe": detalhe, "eventos": eventos}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modo", choices=["grade", "gazebo"], default="gazebo")
    parser.add_argument("--mundo", type=Path, default=Path("mundos/treino.sdf"))
    parser.add_argument("--estrategia", type=Path, default=Path("alunos/estrategia.py"))
    parser.add_argument("--saida", type=Path, default=Path("resultados/tentativa.json"))
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, signal.getsignal(signal.SIGINT))
    mapa = Mapa(args.mundo.with_suffix(".json"))
    gerenciador = carregar(args.estrategia)
    if args.modo == "gazebo":
        from infra.gazebo import Gazebo
        motor = Gazebo()
    else:
        motor = Grade()
    resultado = executar(mapa, gerenciador, motor, args.modo)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n")
    print(f"{resultado['status']} | passos: {resultado['passos']} | {args.saida}")
    if resultado["detalhe"]:
        print(resultado["detalhe"])
    return 0 if resultado["status"] == "sucesso" else 1


if __name__ == "__main__":
    raise SystemExit(main())
