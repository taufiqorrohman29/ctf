import socketserver
import random

with open("flag.txt") as f:
    FLAG = f.read().strip()

# LCG parameters
m = 2**32
a = 1664525
c = 1013904223

seed = random.randint(0, m-1)
state = seed


def next_rand():
    global state
    state = (a * state + c) % m
    return state


class Handler(socketserver.BaseRequestHandler):

    def handle(self):

        numbers = []

        for _ in range(5):
            numbers.append(next_rand())

        msg = "Random numbers:\n"
        for n in numbers:
            msg += str(n) + "\n"

        msg += "\nGuess the next number:\n"

        self.request.sendall(msg.encode())

        try:
            guess = int(self.request.recv(1024).strip())
        except:
            self.request.sendall(b"Invalid input\n")
            return

        real = next_rand()

        if guess == real:
            self.request.sendall(f"Correct! {FLAG}\n".encode())
        else:
            self.request.sendall(b"Wrong!\n")


class ThreadedServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    pass


if __name__ == "__main__":
    HOST, PORT = "0.0.0.0", 13437
    server = ThreadedServer((HOST, PORT), Handler)
    server.serve_forever()
