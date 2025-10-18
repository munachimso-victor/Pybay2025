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

nr = InitNornir(config_file="inventory/config.yaml")

def deploy_core_services(task):
    """
    Renders a Jinja2 template and deploys the configuration to a device.
    """
    # Render the Jinja2 template using variables from inventory
    rendered_config = task.run(
        task=template_file,
        template="core_services.j2",
        path="templates/"
    )
    # Deploy the rendered configuration using Netmiko
    task.run(
        task=netmiko_send_config,
        config_commands=rendered_config.result.splitlines()
    )

print("--- 🚀 Deploying Standardized Core Services ---")
result = nr.run(task=deploy_core_services)
print_result(result)
print("✅ Deployment script finished.\n")
