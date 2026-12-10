"""Transporte do drone. Converte velocidades do mundo para o corpo."""
import math
import threading
import time

from gz.msgs10.boolean_pb2 import Boolean
from gz.msgs10.contacts_pb2 import Contacts
from gz.msgs10.odometry_pb2 import Odometry
from gz.msgs10.twist_pb2 import Twist
from gz.transport13 import Node

from infra.regras import Z_SOLO


def rotacionar(v, q, inversa=False):
    w, x, y, z = q
    if inversa:
        x, y, z = -x, -y, -z
    # q * v * conjugado(q), com q normalizado pela simulação.
    uxv = (y*v[2]-z*v[1], z*v[0]-x*v[2], x*v[1]-y*v[0])
    uxu = (y*uxv[2]-z*uxv[1], z*uxv[0]-x*uxv[2], x*uxv[1]-y*uxv[0])
    return tuple(v[i]+2*w*uxv[i]+2*uxu[i] for i in range(3))


class Gazebo:
    def __init__(self):
        self.node = Node()
        self.pub = self.node.advertise("/entrega/cmd_vel", Twist)
        self.enable = self.node.advertise("/entrega/enable", Boolean)
        self.lock = threading.Lock()
        self.dados = None
        self.colisao = False
        self.t0 = None
        self.ultimo = None
        for tipo, topico, callback in [(Odometry,"/entrega/pose",self._pose), (Contacts,"/entrega/contato",self._contato)]:
            if not self.node.subscribe(tipo, topico, callback):
                raise RuntimeError("Não foi possível assinar " + topico)

    def _pose(self, msg):
        q = msg.pose.orientation
        quat = (q.w, q.x, q.y, q.z)
        yaw = math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
        vel = msg.twist.linear
        mundo = rotacionar((vel.x,vel.y,vel.z), quat)
        with self.lock:
            self.dados = {
                "t": msg.header.stamp.sec+msg.header.stamp.nsec*1e-9,
                "posicao": (msg.pose.position.x,msg.pose.position.y,msg.pose.position.z-Z_SOLO),
                "velocidade": mundo, "q": quat, "yaw":yaw, "recebido":time.monotonic(),
            }

    def _contato(self, msg):
        if msg.contact:
            with self.lock:
                self.colisao = True

    def ler(self):
        fim = time.monotonic()+20
        while time.monotonic() < fim:
            with self.lock:
                dados, contato = self.dados, self.colisao
                dados = dados.copy() if dados else None
            if contato:
                raise RuntimeError("Contato do corpo do drone com o piso.")
            if dados and time.monotonic()-dados["recebido"] < 2:
                return dados
            time.sleep(.02)
        raise RuntimeError("Sem pose recente. Abra o mundo correto e confira Play.")

    def iniciar(self):
        dados = self.ler()
        if max(abs(v) for v in dados["posicao"]) > .10:
            raise RuntimeError("Reabra o cenário para iniciar na base.")
        self.t0 = dados["t"]
        self.ultimo = dados["t"]
        return self.observar()

    def observar(self):
        dados = self.ler()
        if dados["t"] < self.ultimo:
            raise RuntimeError("O cenário foi reiniciado durante a tentativa.")
        self.ultimo = dados["t"]
        return {"tempo":dados["t"]-self.t0,"posicao":dados["posicao"],"velocidade":dados["velocidade"]}

    def aplicar(self, comando):
        vx, vy, vz, armado = comando
        dados = self.ler()
        flag = Boolean()
        flag.data = armado
        self.enable.publish(flag)
        local = rotacionar((vx,vy,vz), dados["q"], inversa=True)
        msg = Twist()
        msg.linear.x, msg.linear.y, msg.linear.z = local
        msg.angular.z = max(-.5,min(.5,-1.5*dados["yaw"]))
        self.pub.publish(msg)
        anterior = dados["t"]
        fim = time.monotonic()+5
        while time.monotonic() < fim:
            if self.ler()["t"] >= anterior + .045:
                return self.observar()
            time.sleep(.008)
        raise RuntimeError("O tempo simulado parou. Confira Play.")

    def fechar(self, sucesso):
        # Comando zero solicita pairar, até o cenário ser fechado pelo operador.
        # Após pouso confirmado, os motores continuam desarmados.
        try:
            self.aplicar((0.0,0.0,0.0,not sucesso))
        finally:
            self.node.unsubscribe("/entrega/pose")
            self.node.unsubscribe("/entrega/contato")
