# CYNFRA - Matriz | RouterOS 7.24.5
# Trechos documentais do export de 27/11/2026, TCC apendice A.
# Mantidos como comentarios: NAO importar diretamente.
# Omitidos: enderecos, MAC, comunidades SNMP, regras completas e identificadores.
#
# /interface ethernet
# set [ find default-name=ether3 ] name=LAN-3
# set [ find default-name=ether4 ] name=LAN-4
# set [ find default-name=ether2 ] name=MGMT
# set [ find default-name=sfp1 ] l2mtu=2000 mtu=2000 name=PAP-FIBRA
# set [ find default-name=ether5 ] l2mtu=2000 mtu=2000 name=PAP-RADIO
# set [ find default-name=ether1 ] name=WAN-MATRIZ
#
# /routing ospf instance
# add name=CYNFRA-OSPF originate-default=if-installed router-id=<ROUTER_ID>
# /routing ospf area
# add instance=CYNFRA-OSPF name=CYNFRA-BACKBONE
# /routing ospf interface-template
# add area=CYNFRA-BACKBONE comment="CYNFRA FIBRA PRINCIPAL" cost=10 interfaces=PAP-FIBRA type=ptp
# add area=CYNFRA-BACKBONE comment="CYNFRA RADIO BACKUP" cost=100 interfaces=PAP-RADIO type=ptp
# add area=CYNFRA-BACKBONE comment="CYNFRA LAN MATRIZ" networks=<LAN_MATRIZ_CIDR> passive
# add area=CYNFRA-BACKBONE comment="CYNFRA MGMT MATRIZ" networks=<MGMT_MATRIZ_CIDR> passive
#
# /ip firewall filter
# add action=accept chain=input comment="Permitir OSPF pela fibra" in-interface=PAP-FIBRA protocol=ospf
# add action=accept chain=input comment="Permitir OSPF pelo radio" in-interface=PAP-RADIO protocol=ospf
# add action=drop chain=forward comment=BLOCK-TELNET dst-port=23 protocol=tcp src-address=<LAN_MATRIZ_CIDR>
# add action=drop chain=forward comment=BLOCK-FTP dst-port=21 protocol=tcp src-address=<LAN_MATRIZ_CIDR>
#
# /ip firewall nat
# add action=masquerade chain=srcnat comment="defconf: masquerade" ipsec-policy=out,none out-interface-list=WAN
#
# /ip service
# set ftp disabled=yes
# set telnet disabled=yes
# set api disabled=yes
# set api-ssl disabled=yes
#
# /system identity
# set name="Cynfra | Matriz"
#
# Verificar ordem das regras, bridge, interfaces e enderecos antes de qualquer aplicacao.
# O export historico inclui regras desabilitadas e configuracoes que requerem revisao.
