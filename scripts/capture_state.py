import json
import os
import sys
from genie.testbed import load

import warnings
import logging

# --- ADD THIS SECTION TO SILENCE WARNINGS ---
# Ignore the specific UserWarning from genie about pkg_resources
warnings.filterwarnings("ignore", category=UserWarning, module='genie.conf.base.__init__')
# Ignore the specific DeprecationWarning from pkg_resources about declare_namespace
warnings.filterwarnings("ignore", category=DeprecationWarning, module='pkg_resources.__init__')

# Optional: Suppress extra logging noise from libraries if needed
logging.getLogger("unicon").setLevel(logging.ERROR)
logging.getLogger("pyats").setLevel(logging.ERROR)

if len(sys.argv) < 2:
    print("Usage: python capture_state.py <output_filename.json>") # <-- Note .json
    sys.exit(1)

output_filename = sys.argv[1]
output_dir = "state_outputs"
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, output_filename)

print(f"--- 🔬 Capturing NTP & Interface State to {output_path} ---")

testbed = load('test_definitions/my_testbed.yaml')
testbed.connect(log_stdout=False)

all_learned_states = {}
features_to_learn = ["ntp", "interface"]

for device_name, device in testbed.devices.items():
    print(f"Learning from {device_name}...")
    device_learned_state = {}

    for feature in features_to_learn:
        try:
            learned_data = device.learn(feature)
            device_learned_state[feature] = learned_data.to_dict()
        except Exception as e:
            print(f"Could not learn '{feature}' from {device_name}: {e}")
            device_learned_state[feature] = {}

    all_learned_states[device_name] = device_learned_state

with open(output_path, "w") as f:
    # Use json.dump() to write a clean JSON file
    json.dump(all_learned_states, f, indent=2)

testbed.disconnect()
print("✅ State capture complete.\n")
