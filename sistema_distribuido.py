import threading
import time
import random



class LamportClock:
    def __init__(self):
        self.time = 0

    def tick(self):
        self.time += 1

    def update(self, received_time):
        self.time = max(self.time, received_time) + 1




class Process:
    def __init__(self, pid, all_processes):
        self.pid = pid
        self.clock = LamportClock()
        self.all = all_processes
        self.coordinator = None
        self.active = True

    def send_message(self, to_pid, message):
        """Simula envio de mensagem entre processos."""
        self.clock.tick()
        print(f"[P{self.pid}] -> [P{to_pid}] | clock={self.clock.time} | msg={message}")

        if to_pid in self.all:
            receiver = self.all[to_pid]
            receiver.receive_message(self.pid, message, self.clock.time)

    def receive_message(self, from_pid, message, timestamp):
        """Simula recebimento de mensagem."""
        self.clock.update(timestamp)
        print(f"[P{self.pid}] recebeu de P{from_pid} | clock={self.clock.time} | msg={message}")



    def start_election(self):
        print(f"\n[P{self.pid}] Iniciando eleição...\n")
        higher = [p for p in self.all if p > self.pid and self.all[p].active]

        if not higher:
            self.coordinator = self.pid
            print(f"--> P{self.pid} virou coordenador!")
            self.notify_all(f"COORD:{self.pid}")
            return

        for p in higher:
            self.send_message(p, "ELECTION")

    def notify_all(self, msg):
        for p in self.all:
            if p != self.pid:
                self.send_message(p, msg)



    lock_owner = None
    lock = threading.Lock()

    def acquire_lock(self):
        with Process.lock:
            if Process.lock_owner is None:
                Process.lock_owner = self.pid
                print(f"P{self.pid} adquiriu o lock")
                return True
            else:
                print(f"P{self.pid} tentou lock mas já está com P{Process.lock_owner}")
                return False

    def release_lock(self):
        with Process.lock:
            if Process.lock_owner == self.pid:
                Process.lock_owner = None
                print(f"P{self.pid} liberou o lock")



    def prepare(self):
        decision = random.choice(["YES", "NO"])
        print(f"P{self.pid} votou {decision}")
        return decision

    def commit(self):
        print(f"P{self.pid} fez COMMIT")

    def abort(self):
        print(f"P{self.pid} fez ABORT")




def simulate():
    
    processes = {
        1: Process(1, {}),
        2: Process(2, {}),
        3: Process(3, {}),
        4: Process(4, {}),
        5: Process(5, {}),
    }


    for p in processes:
        processes[p].all = processes

    p1 = processes[1]
    p2 = processes[2]
    p3 = processes[3]
    p4 = processes[4]
    p5 = processes[5]



    p5.active = False  
    print("\nCoordenador P5 falhou!\n")

    p3.start_election()



    print("\n--- Teste de Mensagens com Relógio Lógico ---\n")
    p1.send_message(2, "HELLO")
    p2.send_message(3, "OK")
    p3.send_message(1, "REPLY")



    print("\n--- Teste de Lock ---\n")
    p1.acquire_lock()
    p2.acquire_lock()
    p1.release_lock()
    p2.acquire_lock()



    print("\n--- Teste 2PC Simplificado ---\n")
    votes = [p.prepare() for p in processes.values()]

    if all(v == "YES" for v in votes):
        for p in processes.values():
            p.commit()
    else:
        for p in processes.values():
            p.abort()


if __name__ == "__main__":
    simulate()
