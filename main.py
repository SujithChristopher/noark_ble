import asyncio
import sys
from bleak import BleakScanner, BleakClient
from bleak.backends.device import BLEDevice


async def scan_available_devices():
    """Scan for available BLE devices."""
    print("🔍 Scanning for available BLE devices...")
    devices = await BleakScanner.discover(timeout=5.0)
    
    if not devices:
        print("No BLE devices found.")
        return []
    
    print(f"\n✅ Found {len(devices)} device(s):\n")
    for i, device in enumerate(devices, 1):
        print(f"{i}. {device.name or 'Unknown'}")
        print(f"   Address: {device.address}")
        rssi = getattr(device, 'rssi', None)
        if rssi is not None:
            print(f"   RSSI: {rssi}")
        print()
    
    return devices


async def scan_paired_devices():
    """Scan for paired BLE devices (Linux-specific)."""
    try:
        import dbus
        print("🔍 Scanning for paired BLE devices from system...")
        
        bus = dbus.SystemBus()
        manager = dbus.Interface(
            bus.get_object("org.bluez", "/"),
            "org.freedesktop.DBus.ObjectManager"
        )
        objects = manager.GetManagedObjects()
        
        paired_devices = []
        for path, ifaces in objects.items():
            device = ifaces.get("org.bluez.Device1")
            if device and device.get("Paired"):
                name = device.get("Name", "Unknown")
                address = device.get("Address")
                connected = device.get("Connected", False)
                paired_devices.append({
                    "name": name,
                    "address": address,
                    "connected": connected,
                    "path": path
                })
        
        if not paired_devices:
            print("No paired BLE devices found.")
            return []
        
        print(f"\n✅ Found {len(paired_devices)} paired device(s):\n")
        for i, dev in enumerate(paired_devices, 1):
            status = "🔗 Connected" if dev["connected"] else "❌ Disconnected"
            print(f"{i}. {dev['name']} [{status}]")
            print(f"   Address: {dev['address']}")
            print(f"   Path: {dev['path']}")
            print()
        
        return paired_devices
    
    except ImportError:
        print("⚠️  dbus module not available. Install with: pip install dbus-python")
        return []
    except Exception as e:
        print(f"⚠️  Could not access paired devices: {e}")
        return []


async def main():
    """Main function to scan devices."""
    print("=" * 50)
    print("BLE Device Scanner")
    print("=" * 50 + "\n")
    
    # Scan for available (discoverable) devices
    await scan_available_devices()
    
    print("\n" + "-" * 50 + "\n")
    
    # Scan for paired devices (Linux only)
    if sys.platform in ["linux", "linux2"]:
        await scan_paired_devices()
    else:
        print("⚠️  Paired device scanning is Linux-specific.")
    
    print("\n" + "=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
