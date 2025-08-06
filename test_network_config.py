import config_network
import logging

def test_network_config():
    # Test logging
    logger = config_network.setup_logging("network_test")
    logger.info("Testing network configuration...")
    
    # Test network info
    net_info = config_network.get_network_info()
    print("\n=== Network Configuration Test ===")
    print(f"Hostname: {net_info['hostname']}")
    print(f"Local IP: {net_info['ip_address']}")
    print(f"Server Port: {net_info['server_port']}")
    print(f"Server URL: {net_info['server_url']}")
    
    # Test database path
    print("\n=== Database Path ===")
    print(f"Database will be created at: {config_network.DB_NAME}")
    
    # Test logging to file
    logger.info("Network configuration test completed successfully!")
    print("\nTest completed. Check the logs directory for detailed logs.")

if __name__ == "__main__":
    test_network_config()
