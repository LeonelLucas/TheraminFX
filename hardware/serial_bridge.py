import socket
import serial
import threading

PORTA_SERIAL = "COM3"
BAUD_RATE = 9600
PORTA_TCP = 7000


def atender(cliente):
    parar = threading.Event()

    with serial.Serial(
        PORTA_SERIAL,
        BAUD_RATE,
        timeout=0.02,
        write_timeout=1
    ) as arduino:

        cliente.setsockopt(
            socket.IPPROTO_TCP,
            socket.TCP_NODELAY,
            1
        )

        cliente.settimeout(0.2)

        def serial_para_tcp():
            try:
                while not parar.is_set():
                    dados = arduino.read(
                        arduino.in_waiting or 1
                    )

                    if dados:
                        cliente.sendall(dados)

            except (OSError, serial.SerialException):
                parar.set()

        thread = threading.Thread(
            target=serial_para_tcp,
            daemon=True
        )

        thread.start()

        try:
            while not parar.is_set():
                try:
                    dados = cliente.recv(4096)
                except socket.timeout:
                    continue

                if not dados:
                    break

                arduino.write(dados)

        finally:
            parar.set()
            thread.join(timeout=1)


def main():
    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    ) as servidor:

        servidor.bind(("0.0.0.0", PORTA_TCP))
        servidor.listen(1)

        print("Serial Bridge iniciado")
        print(f"Arduino: {PORTA_SERIAL}")
        print(f"TCP: {PORTA_TCP}")

        while True:
            cliente, endereco = servidor.accept()

            print(f"Cliente conectado: {endereco}")

            with cliente:
                try:
                    atender(cliente)
                except (OSError, serial.SerialException) as erro:
                    print(f"Erro: {erro}")

            print("Cliente desconectado")


if __name__ == "__main__":
    main()
