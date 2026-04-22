"""Ryu SDN Controller - Access Control Application.

Implements an OpenFlow 1.3 controller using Ryu framework that:
- Maintains a whitelist of authorized hosts (MAC addresses)
- Installs flow rules to allow/block traffic based on source MAC
- Handles PACKET_IN events from the switch
- Logs all access control decisions for audit purposes

This is a real OpenFlow controller that manages switches via the OpenFlow protocol.
"""

from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_CHANGED, MAIN_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet, ethernet, arp, ipv4, icmp
from ryu.lib.mac import haddr_to_bin
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(name)s - %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
log = logging.getLogger("SDN-Controller")


class SDNAccessControlApp(app_manager.RyuApp):
    """Ryu OpenFlow application for access control.
    
    Manages flow rules on OpenFlow switches to:
    - Allow traffic from whitelisted hosts
    - Block traffic from unauthorized hosts
    - Handle ARP and ICMP packets
    
    Supported OpenFlow version: 1.3
    """
    
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        """Initialize the SDN controller with authorized host list.
        
        Authorized hosts are mapped by MAC address and IP address.
        """
        super(SDNAccessControlApp, self).__init__(*args, **kwargs)
        
        # Whitelist: maps MAC addresses to host info
        # Example: "00:00:00:00:00:01" -> {"ip": "10.0.0.1", "name": "h1"}
        self.whitelist = {
            "00:00:00:00:00:01": {"ip": "10.0.0.1", "name": "h1"},  # h1 - authorized
            "00:00:00:00:00:02": {"ip": "10.0.0.2", "name": "h2"},  # h2 - authorized
            "00:00:00:00:00:03": {"ip": "10.0.0.3", "name": "h3"},  # h3 - authorized
            # h4 and h5 intentionally NOT in whitelist for testing access control
        }
        
        # Access log for audit trail
        self.access_log = []
        
        # Flow table tracking
        self.flow_rules = []
        
        log.info("SDN Access Control App initialized")
        log.info("Authorized hosts: %s", ", ".join(
            [f"{info['name']}({mac})" for mac, info in self.whitelist.items()]
        ))

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_CHANGED)
    def switch_features_handler(self, ev):
        """Handle switch connection and install initial flow rules.
        
        Called when a switch connects to the controller.
        Installs:
        1. A default PACKET_IN rule to send unmatched packets to controller
        2. Allow rules for ARP (needed for host discovery)
        
        Args:
            ev (EventOFPSwitchFeatures): Switch features event.
        """
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto.OFPFlowMod
        
        log.info("Switch connected: dpid=%s", format(datapath.id, "016x"))
        
        # Install table-miss flow to send unmatched packets to controller
        match = datapath.ofproto_parser.OFPMatch()
        actions = [datapath.ofproto_parser.OFPActionOutput(ofproto.OFPP_CONTROLLER,
                                                          ofproto.OFPCML_NO_BUFFER)]
        self.add_flow(datapath, 0, match, actions, priority=0)
        
        # Allow ARP broadcasts (needed for host discovery)
        match = datapath.ofproto_parser.OFPMatch(eth_type=0x0806)  # ARP
        actions = [datapath.ofproto_parser.OFPActionOutput(ofproto.OFPP_FLOOD)]
        self.add_flow(datapath, 0, match, actions, priority=10)
        
        log.info("Default flow rules installed on switch %s", format(datapath.id, "016x"))

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        """Handle PACKET_IN events from the switch.
        
        Called when a packet arrives at the switch with no matching flow rule.
        Makes access control decision:
        1. Check if source MAC is in whitelist
        2. If authorized: install allow rule and forward packet
        3. If unauthorized: log decision and drop packet
        
        Args:
            ev (EventOFPPacketIn): Packet-in event from switch.
        """
        msg = ev.msg
        datapath = msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        in_port = msg.match['in_port']
        
        # Parse packet
        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocol(ethernet.ethernet)
        
        if eth is None:
            return
        
        src_mac = eth.src
        dst_mac = eth.dst
        
        # Check access control policy
        allowed = self.check_access(src_mac, dst_mac, pkt)
        
        if allowed:
            # Install allow rule for this flow
            self.install_allow_rule(datapath, in_port, src_mac, dst_mac)
            # Forward the packet on all ports except input port
            self.forward_packet(datapath, msg.data, in_port, ofproto.OFPP_FLOOD)
            log.info("ALLOWED: %s -> %s", src_mac, dst_mac)
        else:
            # Block packet - just drop it, don't install rule
            log.warning("BLOCKED: %s -> %s (unauthorized)", src_mac, dst_mac)
            # Record in access log
            self.log_access(src_mac, dst_mac, "BLOCKED")

    def check_access(self, src_mac, dst_mac, pkt):
        """Check if source MAC is authorized to send traffic.
        
        Main policy enforcement point:
        - Check if source is in whitelist
        - Allow ARP (needed for network operation)
        - Allow ICMP (ping)
        - Block everything else from unauthorized hosts
        
        Args:
            src_mac (str): Source MAC address.
            dst_mac (str): Destination MAC address.
            pkt (packet.Packet): Parsed packet.
            
        Returns:
            bool: True if traffic is allowed, False if blocked.
        """
        # Check if source is whitelisted
        if src_mac not in self.whitelist:
            self.log_access(src_mac, dst_mac, "BLOCKED")
            return False
        
        # Get packet type
        arp_pkt = pkt.get_protocol(arp.arp)
        ipv4_pkt = pkt.get_protocol(ipv4.ipv4)
        icmp_pkt = pkt.get_protocol(icmp.icmp)
        
        # Allow ARP for authorized hosts
        if arp_pkt:
            self.log_access(src_mac, dst_mac, "ALLOWED")
            return True
        
        # Allow ICMP (ping) for authorized hosts
        if icmp_pkt:
            self.log_access(src_mac, dst_mac, "ALLOWED")
            return True
        
        # Allow IPv4 traffic from whitelisted sources
        if ipv4_pkt:
            self.log_access(src_mac, dst_mac, "ALLOWED")
            return True
        
        # Default: allow other traffic from whitelisted sources
        self.log_access(src_mac, dst_mac, "ALLOWED")
        return True

    def install_allow_rule(self, datapath, in_port, src_mac, dst_mac):
        """Install a flow rule to allow traffic between src and dst.
        
        Creates a high-priority rule so future packets matching this flow
        are handled directly by the switch without controller intervention.
        
        Args:
            datapath: OpenFlow datapath (switch).
            in_port (int): Input port on switch.
            src_mac (str): Source MAC address.
            dst_mac (str): Destination MAC address.
        """
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        
        # Match rule: source MAC and destination MAC
        match = parser.OFPMatch(eth_src=src_mac, eth_dst=dst_mac)
        
        # Action: forward to all ports except input port
        actions = [parser.OFPActionOutput(ofproto.OFPP_FLOOD)]
        
        # Install rule with high priority (will match before table-miss)
        self.add_flow(datapath, in_port, match, actions, priority=20)
        log.info("Flow rule installed: %s -> %s (allow)", src_mac, dst_mac)

    def add_flow(self, datapath, in_port, match, actions, priority=0):
        """Install a flow rule on the switch.
        
        Args:
            datapath: OpenFlow datapath (switch).
            in_port (int): Input port match (0 = any).
            match: OFP flow match specification.
            actions (list): List of OFP actions.
            priority (int): Rule priority (higher = matched first).
        """
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        
        # Create flow modification command
        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]
        mod = parser.OFPFlowMod(
            datapath=datapath,
            priority=priority,
            match=match,
            instructions=inst
        )
        
        datapath.send_msg(mod)
        self.flow_rules.append({
            "datapath": format(datapath.id, "016x"),
            "priority": priority,
            "src": match.get('eth_src', '*'),
            "dst": match.get('eth_dst', '*'),
            "action": "allow"
        })

    def forward_packet(self, datapath, data, in_port, out_port):
        """Forward a packet out a specific port.
        
        Args:
            datapath: OpenFlow datapath (switch).
            data: Packet data bytes.
            in_port (int): Input port that packet arrived on.
            out_port (int): Output port to send packet on.
        """
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        
        actions = [parser.OFPActionOutput(out_port)]
        out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=ofproto.OFP_NO_BUFFER,
            in_port=in_port,
            actions=actions,
            data=data
        )
        datapath.send_msg(out)

    def log_access(self, src_mac, dst_mac, action):
        """Record an access control decision in the audit log.
        
        Args:
            src_mac (str): Source MAC address.
            dst_mac (str): Destination MAC address.
            action (str): "ALLOWED" or "BLOCKED".
        """
        entry = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "src": src_mac,
            "dst": dst_mac,
            "action": action
        }
        self.access_log.append(entry)
