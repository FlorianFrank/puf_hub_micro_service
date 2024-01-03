import ipaddress
import socket

import psutil


def get_network_info(interface_name):
    try:
        # Get all network interfaces
        all_interfaces = psutil.net_if_addrs()

        # Check if the specified interface exists
        if interface_name in all_interfaces:
            # Find the first IPv4 address and netmask associated with the specified interface
            for address in all_interfaces[interface_name]:
                if address.family == socket.AF_INET:
                    ip_address = address.address
                    netmask = address.netmask
                    network = ipaddress.IPv4Network(f"{ip_address}/{netmask}", strict=False)
                    return ip_address, netmask, network
            # If no IPv4 address is found, return None
            return None, None, None
        else:
            print(f"Interface '{interface_name}' not found.")
            return None, None, None
    except Exception as e:
        print(f"Error getting network information: {e}")
        return None, None, None

def generate_ip_list(network):
    try:
        # Generate a list of all IP addresses in the network range
        ip_list = [str(ip) for ip in network.hosts()]
        return ip_list
    except Exception as e:
        print(f"Error generating IP address list: {e}")
        return None
