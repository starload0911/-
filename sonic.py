import json
import socket
import time

TRIG_PIN = 23
ECHO_PIN = 24
THRESHOLD_CM = 15.0
HOLD_SECONDS = 3.0
RELEASE_HOLD_SECONDS = 2.0
TAS_HOST = "127.0.0.1"
TAS_PORT = 3105


def read_distance_cm_mock():
    """실제 RPi.GPIO 환경이 아닐 때 테스트하기 위한 더미 거리 함수."""
    return 12.0


def send_cin_via_tas(payload: dict, host=TAS_HOST, port=TAS_PORT):
    message = (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8")
    with socket.create_connection((host, port), timeout=3) as sock:
        sock.sendall(message)


def run_loop():
    state = "RESOLVED"
    request_count = 0
    near_start = None
    far_start = None

    while True:
        distance = read_distance_cm_mock()
        now = time.time()

        if distance <= THRESHOLD_CM:
            far_start = None
            if near_start is None:
                near_start = now
            elif state == "RESOLVED" and (now - near_start) >= HOLD_SECONDS:
                state = "REQUESTING"
                request_count += 1
                send_cin_via_tas({
                    "status": state,
                    "distance_cm": round(distance, 2),
                    "timestamp": int(now),
                    "count": request_count,
                })
        else:
            near_start = None
            if state == "REQUESTING":
                if far_start is None:
                    far_start = now
                elif (now - far_start) >= RELEASE_HOLD_SECONDS:
                    state = "RESOLVED"
                    send_cin_via_tas({
                        "status": state,
                        "distance_cm": round(distance, 2),
                        "timestamp": int(now),
                        "count": request_count,
                    })

        time.sleep(0.2)


if __name__ == "__main__":
    run_loop()
