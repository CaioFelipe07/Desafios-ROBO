"""Adaptador entre ações da grade e velocidades no Gazebo Harmonic."""
import math
import threading
import time

from gz.msgs10.contacts_pb2 import Contacts
from gz.msgs10.odometry_pb2 import Odometry
from gz.msgs10.twist_pb2 import Twist
from gz.transport13 import Node

from infra.grade import PASSO

ANGULO = {"L": 0, "N": math.pi / 2, "O": math.pi, "S": -math.pi / 2}


def erro_angular(alvo, atual):
    return math.atan2(math.sin(alvo - atual), math.cos(alvo - atual))


def limitar(x, maximo):
    return max(-maximo, min(maximo, x))


class Gazebo:
    def __init__(self):
        self.node = Node()
        self.pub = self.node.advertise("/ronda/cmd_vel", Twist)
        self.lock = threading.Lock()
        self.pose = None
        self.colisao = False
        self.origem_tempo = None
        if not self.node.subscribe(Odometry, "/ronda/pose", self._pose):
            raise RuntimeError("Não foi possível assinar /ronda/pose.")
        if not self.node.subscribe(Contacts, "/ronda/contato", self._contato):
            raise RuntimeError("Não foi possível assinar /ronda/contato.")

    def _contato(self, msg):
        if msg.contact:
            with self.lock:
                self.colisao = True

    def _pose(self, msg):
        q = msg.pose.orientation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y*q.y + q.z*q.z))
        t = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9
        with self.lock:
            self.pose = (t, msg.pose.position.x, msg.pose.position.y, yaw, time.monotonic())

    def publicar(self, v=0.0, w=0.0):
        msg = Twist()
        msg.linear.x = v
        msg.angular.z = w
        self.pub.publish(msg)

    def ler(self):
        fim = time.monotonic() + (20 if self.origem_tempo is None else 6)
        while time.monotonic() < fim:
            with self.lock:
                pose, colisao = self.pose, self.colisao
            if colisao:
                raise RuntimeError("Contato físico detectado.")
            if pose and time.monotonic() - pose[4] < 2:
                return pose[:4]
            time.sleep(.025)
        raise RuntimeError("Sem pose recente. Abra o cenário correto e confira Play.")

    def iniciar(self):
        t, x, y, rumo = self.ler()
        if math.hypot(x, y) > .10 or abs(erro_angular(0, rumo)) > .15:
            raise RuntimeError("Reabra o mundo antes de começar uma nova tentativa.")
        self.origem_tempo = t

    def tempo(self):
        return self.ler()[0] - self.origem_tempo

    def aguardar(self, segundos):
        inicio = self.ler()
        anterior = inicio
        fim = time.monotonic() + 40
        while time.monotonic() < fim:
            self.publicar()
            atual = self.ler()
            if atual[0] < anterior[0]:
                raise RuntimeError("O relógio foi reiniciado durante a tentativa.")
            if math.hypot(atual[1]-inicio[1], atual[2]-inicio[2]) > .025:
                inicio = atual
            anterior = atual
            if atual[0] - inicio[0] >= segundos:
                return
            time.sleep(.02)
        raise RuntimeError("A inspeção não avançou. Confira Play.")

    def deslocar(self, destino, direcao):
        gx, gy = (c * PASSO for c in destino)
        angulo = ANGULO[direcao]
        t0 = self.ler()[0]
        fim = time.monotonic() + 65
        while time.monotonic() < fim:
            t, x, y, yaw = self.ler()
            if not t0 <= t <= t0 + 12:
                break
            erro = erro_angular(angulo, yaw)
            if abs(erro) <= .035:
                break
            self.publicar(w=limitar(3 * erro, 1.3))
            time.sleep(.02)
        else:
            raise RuntimeError("Tempo de giro esgotado. Confira Play.")
        if abs(erro) > .035:
            raise RuntimeError("O robô não concluiu o giro.")
        self.publicar()
        t0 = self.ler()[0]
        fim = time.monotonic() + 65
        while time.monotonic() < fim:
            t, x, y, yaw = self.ler()
            if not t0 <= t <= t0 + 12:
                break
            dx, dy = gx - x, gy - y
            distancia = math.hypot(dx, dy)
            if distancia <= .05:
                self.aguardar(.20)
                return
            erro = erro_angular(math.atan2(dy, dx), yaw)
            v = min(.46, max(.055, 1.35 * distancia)) * max(0, math.cos(erro))
            self.publicar(v, limitar(3 * erro, 1.15))
            time.sleep(.02)
        raise RuntimeError("O carrinho não alcançou o centro da célula.")

    def parar(self):
        for _ in range(8):
            self.publicar()
            time.sleep(.025)
        self.node.unsubscribe("/ronda/pose")
        self.node.unsubscribe("/ronda/contato")
