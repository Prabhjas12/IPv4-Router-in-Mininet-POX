from pox.core import core
import pox.openflow.libopenflow_01 as of

log = core.getLogger()

class Final(object):
    def __init__(self, connection):
        self.connection = connection
        connection.addListeners(self)

    def do_final(self, packet, packet_in, port_on_switch, switch_id):
        log.debug("Packet received on switch %s at port %s" % (switch_id, port_on_switch))

        ip_packet = packet.find('ipv4')
        if not ip_packet:
            log.debug("No IPv4 packet found, flooding")
            self.flood(packet_in)
            return

        src_ip = str(ip_packet.srcip)
        dst_ip = str(ip_packet.dstip)

        log.debug("IPv4 Packet: src_ip=%s, dst_ip=%s" % (src_ip, dst_ip))

        # Blocking rules
        if src_ip == '108.35.24.113':
            if dst_ip.startswith('128.114.1.') or dst_ip.startswith('128.114.2.') or dst_ip == '128.114.3.178':
                log.debug("Blocking packet from untrusted host %s to %s" % (src_ip, dst_ip))
                return

        if src_ip == '192.47.38.109':
            if dst_ip.startswith('128.114.2.') or dst_ip == '128.114.3.178':
                log.debug("Blocking packet from trusted host %s to %s" % (src_ip, dst_ip))
                return

        if (src_ip.startswith('128.114.1.') and dst_ip.startswith('128.114.2.')) or (src_ip.startswith('128.114.2.') and dst_ip.startswith('128.114.1.')):
            log.debug("Blocking inter-department ICMP packet from %s to %s" % (src_ip, dst_ip))
            return

        # Default routing
        out_port = self.get_out_port(dst_ip, switch_id)
        if out_port:
            log.debug("Sending packet from %s to %s out port %s" % (src_ip, dst_ip, out_port))
            self.send_packet(packet_in, out_port)
        else:
            log.debug("No valid output port found for destination IP %s, flooding" % dst_ip)
            self.flood(packet_in)

    def flood(self, packet_in):
        msg = of.ofp_packet_out()
        msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
        if packet_in.buffer_id != -1:
            msg.buffer_id = packet_in.buffer_id
        else:
            msg.data = packet_in
        msg.in_port = packet_in.in_port
        self.connection.send(msg)

    def send_packet(self, packet_in, out_port):
        msg = of.ofp_flow_mod()
        msg.match = of.ofp_match.from_packet(packet_in)
        msg.idle_timeout = 30
        msg.hard_timeout = 30
        msg.actions.append(of.ofp_action_output(port=out_port))
        if packet_in.buffer_id != -1:
            msg.buffer_id = packet_in.buffer_id
        else:
            msg.data = packet_in
        msg.in_port = packet_in.in_port
        self.connection.send(msg)

    def get_out_port(self, dst_ip, switch_id):
        if switch_id == 1:  # s1
            if dst_ip.startswith('128.114.1.'):
                return 1 if dst_ip.endswith('.101') else 2 if dst_ip.endswith('.102') else 3 if dst_ip.endswith('.103') else 4
            else:
                return 5  # Port to core switch s4
        elif switch_id == 2:  # s2
            if dst_ip.startswith('128.114.2.'):
                return 1 if dst_ip.endswith('.201') else 2 if dst_ip.endswith('.202') else 3 if dst_ip.endswith('.203') else 4
            else:
                return 5  # Port to core switch s4
        elif switch_id == 3:  # s3
            if dst_ip == '128.114.3.178':
                return 1
            else:
                return 5  # Port to core switch s4
        elif switch_id == 4:  # s4 (core switch)
            if dst_ip.startswith('128.114.1.'):
                return 3  # Port to s1
            elif dst_ip.startswith('128.114.2.'):
                return 4  # Port to s2
            elif dst_ip.startswith('128.114.3.'):
                return 5  # Port to s3
            elif dst_ip == '192.47.38.109':
                return 1  # Port to Trusted Host
            elif dst_ip == '108.35.24.113':
                return 2  # Port to Untrusted Host
        return None

    def _handle_PacketIn(self, event):
        packet = event.parsed
        if not packet.parsed:
            log.warning("Ignoring incomplete packet")
            return
        packet_in = event.ofp
        self.do_final(packet, packet_in, event.port, event.dpid)

def launch():
    def start_switch(event):
        log.debug("Controlling %s" % (event.connection,))
        Final(event.connection)
    core.openflow.addListenerByName("ConnectionUp", start_switch)
