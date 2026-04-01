import asyncio
import random
from bless import (
    BlessServer,
    BlessGATTCharacteristic,
    GATTCharacteristicProperties,
    GATTAttributePermissions
)

SERVICE_UUID = "A07498CA-AD5B-474E-940D-16F1FBE7E8CD"
CHAR_UUID = "51FF12BB-3ED8-46E5-B4F9-D64E2FEC021B"

def read_request_handler(characteristic: BlessGATTCharacteristic, **kwargs) -> bytearray:
    """Callback for when a client reads the characteristic."""
    random_num = random.randint(1, 100)
    print(f"📡 Client requested data. Sending random number: {random_num}")
    return str(random_num).encode('utf-8')

async def main():
    print("=" * 50)
    print("BLE Random Number Server")
    print("=" * 50 + "\n")

    server_name = "RPi_Random_Gen"
    server = BlessServer(name=server_name)

    # ADDED AWAIT HERE
    await server.add_new_service(SERVICE_UUID)

    initial_value = b"0"
    
    # ADDED AWAIT HERE
    await server.add_new_characteristic(
        SERVICE_UUID,
        CHAR_UUID,
        GATTCharacteristicProperties.read,
        initial_value,
        GATTAttributePermissions.readable
    )

    server.read_request_func = read_request_handler

    print(f"🚀 Starting BLE server...")
    await server.start()
    print(f"✅ Now advertising as '{server_name}'")
    print("🔎 Use a BLE scanner app on your phone to find it.")
    
    try:
        await asyncio.sleep(3600)
    except KeyboardInterrupt:
        print("\n❌ Stopping server...")
    finally:
        await server.stop()

if __name__ == "__main__":
    asyncio.run(main())