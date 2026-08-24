import network
import socket
from machine import Pin
from neopixel import NeoPixel

# ESP32 C6 HTTP SERVER
# /led/on
# /led/off
# /led/status

# --- Config ---
LED_PIN = 8
WIFI_SSID = "ABCD1234"
WIFI_PASSWORD = "xxxxxxxx"

pin = Pin(LED_PIN, Pin.OUT)
np = NeoPixel(pin, 1)

LED_COLOR = (20, 20, 20)
LED_OFF = (0, 0, 0)


def led_on():
    np[0] = LED_COLOR
    np.write()


def led_off():
    np[0] = LED_OFF
    np.write()


def led_is_on():
    return np[0] != LED_OFF


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Connecting to WiFi...")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        while not wlan.isconnected():
            pass
    print("Connected! IP:", wlan.ifconfig()[0])
    return wlan.ifconfig()[0]


def build_response(status_code, body):
    status_text = "OK" if status_code == 200 else "Not Found"
    response = "HTTP/1.1 {} {}\r\n".format(status_code, status_text)
    response += "Content-Type: application/json\r\n"
    response += "Connection: close\r\n\r\n"
    response += body
    return response


def handle_request(request):
    try:
        first_line = request.split("\r\n")[0]
        method, path, _ = first_line.split(" ")
    except (IndexError, ValueError):
        return build_response(404, '{"error": "bad request"}')

    if path == "/led/on":
        led_on()
        return build_response(200, '{"led": "on"}')
    elif path == "/led/off":
        led_off()
        return build_response(200, '{"led": "off"}')
    elif path == "/led/status":
        state = "on" if led_is_on() else "off"
        return build_response(200, '{{"led": "{}"}}'.format(state))
    else:
        return build_response(404, '{"error": "route not found"}')


def start_server():
    ip = connect_wifi()

    addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(addr)
    s.listen(1)

    print("Server listening on http://{}".format(ip))
    print("Routes: GET /led/on | GET /led/off | GET /led/status")

    while True:
        conn, client_addr = s.accept()
        try:
            request = conn.recv(1024).decode("utf-8")
            if request:
                response = handle_request(request)
                conn.send(response)
        except Exception as e:
            print("Error handling request:", e)
        finally:
            conn.close()


if __name__ == "__main__":
    start_server()