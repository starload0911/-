import json
import paho.mqtt.client as mqtt

MQTT_HOST = "127.0.0.1"
MQTT_PORT = 1883
MQTT_TOPIC = "/oneM2M/req/Mobius/lab_help_ae/help_status"
MARKER_POS = (10, 70, 10)
MARKER_BLOCK_ID = 152  # 레드스톤 블록 예시


class MockMinecraft:
    """mcpi 미설치 환경에서도 스냅샷/복구 로직을 검증하기 위한 스텁."""
    def __init__(self):
        self.blocks = {}

    def getBlock(self, x, y, z):
        return self.blocks.get((x, y, z), 0)

    def setBlock(self, x, y, z, block_id):
        self.blocks[(x, y, z)] = block_id
        print(f"[MC] ({x},{y},{z}) -> {block_id}")


mc = MockMinecraft()
saved_snapshot = {}


def handle_status_event(payload: dict):
    status = payload.get("status")
    x, y, z = MARKER_POS

    if status == "REQUESTING":
        if (x, y, z) not in saved_snapshot:
            saved_snapshot[(x, y, z)] = mc.getBlock(x, y, z)
        mc.setBlock(x, y, z, MARKER_BLOCK_ID)
    elif status == "RESOLVED":
        prev_block = saved_snapshot.pop((x, y, z), 0)
        mc.setBlock(x, y, z, prev_block)


def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode("utf-8"))
        handle_status_event(data)
    except json.JSONDecodeError:
        print("[WARN] Invalid JSON payload")


def main():
    client = mqtt.Client()
    client.on_message = on_message
    client.connect(MQTT_HOST, MQTT_PORT, 60)
    client.subscribe(MQTT_TOPIC)
    client.loop_forever()


if __name__ == "__main__":
    # 로컬 단독 확인용 예시
    handle_status_event({"status": "REQUESTING", "count": 1})
    handle_status_event({"status": "RESOLVED", "count": 1})
