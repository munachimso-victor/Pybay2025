# tests/test_deployment.py
import json
import pytest  # Make sure pytest is imported
from genie.utils.diff import Diff
from nornir import InitNornir

# --- SETUP ---
# Load the Nornir inventory - our source of truth for variables
nr = InitNornir(config_file="inventory/config.yaml")

def load_state(filename):
    """Helper function to load the captured JSON state files."""
    with open(f"state_outputs/{filename}") as f:
        return json.load(f)

# Load the captured states - our source of truth for operational data
PRE_STATE = load_state("pre-change-state.json")
POST_STATE = load_state("post-change-state.json")

# --- TESTS ---
# Use pytest.mark.parametrize to run tests for each device in the Nornir inventory
@pytest.mark.parametrize("device_name", nr.inventory.hosts.keys())
def test_ntp_server_is_correct(device_name):
    """Test 1: Was the NTP change SUCCESSFUL on this device?"""

    # Get the host object and its expected NTP server from Nornir
    host = nr.inventory.hosts[device_name]
    expected_ntp = host["ntp_server"]

    # Safely access the operational state for this device from POST_STATE
    # Note: NX-OS might store NTP associations under 'management' VRF if configured there
    # This example assumes default VRF for simplicity.
    associations = POST_STATE.get(device_name, {}).get('ntp', {}).get('info', {}).get('vrf', {}).get('default', {}).get('associations', {}).get('address', {})

    assert associations is not None and expected_ntp in associations, \
        f"NTP server {expected_ntp} was not found on {device_name}"

@pytest.mark.parametrize("device_name", nr.inventory.hosts.keys())
def test_loopback_ip_is_correct(device_name):
    """Test 2: Was the Loopback change SUCCESSFUL on this device?"""

    # Get the host object and its expected IP from Nornir
    host = nr.inventory.hosts[device_name]
    expected_ip = host["loopback0_ip"]

    # Safely access the operational state for this device from POST_STATE
    interfaces = POST_STATE.get(device_name, {}).get('interface', {}).get('info', {})
    loopback_data = interfaces.get('Loopback0', {})

    # Check if Loopback0 exists and has the correct IP/prefix
    assert loopback_data and loopback_data.get('ipv4', {}).get(f'{expected_ip}/32'), \
        f"Loopback0 with IP {expected_ip} not found on {device_name}"


def test_no_unintended_changes():
    """Test 3: Was the change SAFE across ALL devices?"""
    # Define keys to ignore during the diff (operational noise)
    exclude_keys = [
        'accounting', 'counters', 'rate', 'last_change', 'in_octets',
        'in_pkts', 'out_octets', 'out_pkts', 'root_dispersion', 'refid',
        'in_multicast_pkts', 'in_unicast_pkts', 'out_multicast_pkts',
        'root_delay', 'last_clear'
    ]

    diff = Diff(PRE_STATE, POST_STATE, exclude=exclude_keys)
    diff.findDiff()

    print("\n--- DETECTED CHANGES (after excluding noise) ---")
    print(diff)
    print("----------------------------------------------")

    # If the diff is not empty after excluding noise, fail the test
    if diff.diffs:
        clean_diff_str = str(diff)
        # Check for any unexpected modifications or removals
        if 'modified' in clean_diff_str or 'removed' in clean_diff_str:
             print(f"Found unintended changes:\n{diff}")
             assert False, "The diff is not clean. Unintended modifications or removals were found."
    else:
        # If the diff is empty, our additions didn't happen
        assert False, "The diff was empty, meaning the intended configuration was not added."
