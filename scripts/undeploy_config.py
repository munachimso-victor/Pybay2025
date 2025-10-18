from nornir import InitNornir
from nornir_jinja2.plugins.tasks import template_file
from nornir_netmiko.tasks import netmiko_send_config
from nornir_utils.plugins.functions import print_result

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

# Initialize Nornir using the same config file
nr = InitNornir(config_file="inventory/config.yaml")

def undeploy_core_services(task):
    """
    Renders the "undo" Jinja2 template and deploys the teardown
    configuration to a device.
    """
    # Render the UNDO template using variables from inventory
    rendered_config = task.run(
        task=template_file,
        template="undo_core_services.j2",
        path="templates/"
    )
    # Deploy the rendered "no" commands using Netmiko
    task.run(
        task=netmiko_send_config,
        config_commands=rendered_config.result.splitlines()
    )

print("--- 🔥 Tearing Down Standardized Core Services ---")
result = nr.run(task=undeploy_core_services)
print_result(result)
print("✅ Teardown script finished.\n")
