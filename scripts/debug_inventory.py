# scripts/debug_inventory.py
from nornir import InitNornir
from pprint import pprint

# Initialize Nornir
nr = InitNornir(config_file="inventory/config.yaml")

# Get the specific host we are having trouble with
xr_host = nr.inventory.hosts["xrv9k"]

print("--- Displaying data for host: iosxr9k-1 ---")
pprint(xr_host.dict())

print("\n--- Specifically checking connection_options ---")
pprint(xr_host.connection_options)
