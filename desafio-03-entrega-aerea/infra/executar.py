"""Executor e registro. Modos matemático e Gazebo usam as mesmas funções."""
import argparse
import csv
import importlib.util
import json
import math
from pathlib import Path
import signal
import time

from infra.regras import ALTURA_VOO, avaliar, criar_avaliacao


class Matematico:
    def __init__(self):
        self.tempo = 0.0
        self.posicao = [0.0,0.0,0.0]
        self.velocidade = [0.0,0.0,0.0]

    def iniciar(self):
        return self.observar()

    def observar(self):
        return {"tempo":self.tempo,"posicao":tuple(self.posicao),"velocidade":tuple(self.velocidade)}

    def aplicar(self, comando):
        for i in range(3):
            alvo = comando[i] if comando[3] else (0.0 if i<2 else -.20)
            self.velocidade[i] += (alvo-self.velocidade[i])*.25
            self.posicao[i] += self.velocidade[i]*.05
        if self.posicao[2] < 0:
            self.posicao[2] = 0
            self.velocidade = [0.0,0.0,0.0]
        self.tempo += .05
        return self.observar()

    def fechar(self, sucesso):
        pass


def carregar(arquivo):
    spec = importlib.util.spec_from_file_location("estrategia_grupo",arquivo)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def validar(comando):
    if not isinstance(comando, (tuple,list)) or len(comando)!=4 or not isinstance(comando[3],bool):
        raise ValueError("O gerenciador deve devolver (vx, vy, vz, armado).")
    for valor, limite in zip(comando[:3],(.5,.5,.35)):
        if isinstance(valor,bool) or not isinstance(valor,(int,float)) or not math.isfinite(valor) or abs(valor)>limite+1e-9:
            raise ValueError("Velocidade inválida. Limites: vx/vy ±0.50, vz ±0.35.")


def executar(modulo, motor, destino, saida):
    memoria = modulo.criar_memoria()
    avaliacao = criar_avaliacao()
    status, erro, obs = "interrompido",None,None
    etapas = []
    inicio_real = time.monotonic()
    anterior = None
    signal.signal(signal.SIGTERM, signal.getsignal(signal.SIGINT))
    try:
        obs = motor.iniciar()
        with saida.with_suffix(".csv").open("w",newline="") as arquivo:
            csvout = csv.writer(arquivo)
            csvout.writerow(["tempo_s","etapa","x","y","altura","vx","vy","vz","armado"])
            while time.monotonic()-inicio_real < 600:
                obs = obs | {"destino":tuple(destino),"altura_voo":ALTURA_VOO}
                comando = modulo.decidir(obs.copy(), memoria)
                validar(comando)
                if memoria["etapa"] != anterior:
                    print(f"{obs['tempo']:.2f} s | {memoria['etapa']} | {obs['posicao']}",flush=True)
                    anterior = memoria["etapa"]
                    etapas.append({"tempo":obs["tempo"],"etapa":anterior})
                status_atual = avaliar(obs,avaliacao,comando[3],memoria["etapa"])
                csvout.writerow([obs["tempo"],memoria["etapa"],*obs["posicao"],*comando])
                if status_atual is not None:
                    status = status_atual
                    break
                obs = motor.aplicar(comando)
            else:
                status = "limite_de_tempo_real"
    except KeyboardInterrupt:
        erro = "Interrompido pelo operador."
    except Exception as exc:
        status, erro = "erro",str(exc)
    finally:
        try:
            motor.fechar(status=="sucesso")
        except Exception as exc:
            erro = (erro+"; " if erro else "")+"Encerramento: "+str(exc)
    resultado = {
        "status":status,"erro":erro,"destino":destino,
        "tempo_s":obs["tempo"] if obs else None,
        "posicao_final":obs["posicao"] if obs else None,
        "pairou":avaliacao["pairou"],"etapas":etapas,
    }
    saida.with_suffix(".json").write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(resultado,ensure_ascii=False,indent=2))
    return resultado


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modo",choices=["matematico","gazebo"],default="gazebo")
    parser.add_argument("--mundo",type=Path,default=Path("mundos/treino.sdf"))
    parser.add_argument("--estrategia",type=Path,default=Path("alunos/estrategia.py"))
    parser.add_argument("--saida",type=Path,default=Path("resultados/tentativa.json"))
    args = parser.parse_args()
    args.saida.parent.mkdir(parents=True,exist_ok=True)
    destino = json.loads(args.mundo.with_suffix(".json").read_text())["destino"]
    modulo = carregar(args.estrategia)
    if args.modo=="gazebo":
        from infra.gazebo import Gazebo
        motor = Gazebo()
    else:
        motor = Matematico()
    resultado = executar(modulo,motor,destino,args.saida)
    return 0 if resultado["status"]=="sucesso" else 1


if __name__=="__main__":
    raise SystemExit(main())
