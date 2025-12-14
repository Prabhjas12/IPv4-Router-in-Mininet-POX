#r!/usr/bin/python

from mininet.topo import Topo
from mininet.net import Mininet
from mininet.util import dumpNodeConnections
from mininet.log import setLogLevel
from mininet.cli import CLI
from mininet.node import RemoteController
from mininet.link import TCLink

class final_topo(Topo):
	def build(self):
		#adding hosts for floor 1
		h1 = self.addHost('h1', mac='00:00:00:00:01:01', ip='128.114.1.101/24', defaultRoute='h1-eth0')
		h2 = self.addHost('h2', mac='00:00:00:00:01:02', ip='128.114.1.102/24', defaultRoute='h2-eth0')
		h3 = self.addHost('h3', mac='00:00:00:00:01:03', ip='128.114.1.103/24', defaultRoute='h3-eth0')
		h4 = self.addHost('h4', mac='00:00:00:00:01:04', ip='128.114.1.104/24', defaultRoute='h4-eth0')
	
		#adding hosts for floor 2
		h5 = self.addHost('h5', mac='00:00:00:00:02:01', ip='128.114.2.201/24', defaultRoute='h5-eth0')
		h6 = self.addHost('h6', mac='00:00:00:00:02:02', ip='128.114.2.202/24', defaultRoute='h6-eth0')
		h7 = self.addHost('h7', mac='00:00:00:00:02:03', ip='128.114.2.203/24', defaultRoute='h7-eth0')
		h8 = self.addHost('h8', mac='00:00:00:00:02:04', ip='123.114.2.204/24', defaultRoute='h8-eth0')
	
		#adding trusted and untrusted hosts
		h9 = self.addHost('h9', mac='00:00:00:00:03:01', ip='192.47.38.109/24', defaultRoute='h9-eth0')
		h10 = self.addHost('h10', mac='00:00:00:00:04:01', ip='108.35.24.113/24', defaultRoute='h10-eth0')

		#adding the LLM server
		h11 = self.addHost('h11', mac='00:00:00:00:05:01', ip='128.114.3.178/24', defaultRoute='h11-eth0')

		#addingh switches with specified DPIDs
		s1 = self.addSwitch('s1', dpid='0000000000000001')
		s2 = self.addSwitch('s2', dpid='0000000000000002')
		s3 = self.addSwitch('s3', dpid='0000000000000003')
		s4 = self.addSwitch('s4', dpid='0000000000000004')

		#connecting hosts to swtiches
		self.addLink(s1, h1, port1=1, port2=0, cls=TCLink)
		self.addLink(s1, h2, port1=2, port2=0, cls=TCLink)
		self.addLink(s1, h3, port1=3, port2=0, cls=TCLink)
		self.addLink(s1, h4, port1=4, port2=0, cls=TCLink)

		self.addLink(s2, h5, port1=1, port2=0, cls=TCLink)
		self.addLink(s2, h6, port1=2, port2=0, cls=TCLink)
		self.addLink(s2, h7, port1=3, port2=0, cls=TCLink)
		self.addLink(s2, h8, port1=4, port2=0, cls=TCLink)

		self.addLink(s3, h11, port1=1, port2=0, cls=TCLink)		

		#connecting trusted and untrusted hosts to the core switch
		self.addLink(s4, h9, port1=1, port2=0, cls=TCLink)
		self.addLink(s4, h10, port1=2, port2=0, cls=TCLink)
		
		#connecting switches to the core switch
		self.addLink(s4, s1, port1=3, port2=5, cls=TCLink)
		self.addLink(s4, s2, port1=4, port2=5, cls=TCLink)
		self.addLink(s4, s3, port1=5, port2=5, cls=TCLink)
		
def configure():
	topo = final_topo()
	net = Mininet(topo=topo, controller=RemoteController)
	net.start()

	#dump connections
	dumpNodeConnections(net.hosts)
	
	#start CLI
	CLI(net)
	
	net.stop()
	
if __name__ == '__main__':
	configure()


