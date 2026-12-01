# CYNFRA - Filial | RouterOS 7.24.5
# Trechos documentais do export de 27/11 e correcao de 30/11/2026.
# TCC apendice B. NAO importar diretamente.
# Omitidos: enderecos, MAC, comunidades SNMP e regras de NAT experimentais.
#
# /interface ethernet
# set [ find default-name=ether3 ] name=LAN-3
# set [ find default-name=ether4 ] name=LAN-4
# set [ find default-name=ether2 ] name=MGMT
# set [ find default-name=sfp1 ] l2mtu=2000 mtu=2000 name=PAP-FIBRA
# set [ find default-name=ether5 ] l2mtu=2000 mtu=2000 name=PAP-RADIO poe-out=forced-on
# set [ find default-name=ether1 ] name=WAN-FILIAL
#
# ATENCAO: PoE forcado exige verificacao de compatibilidade eletrica do equipamento.
#
# /routing ospf instance
# add name=ospf-v2 router-id=<ROUTER_ID>
# /routing ospf area
# add instance=ospf-v2 name=backbone
# /routing ospf interface-template
# add area=backbone cost=10 interfaces=PAP-FIBRA type=ptp
# add area=backbone cost=100 interfaces=PAP-RADIO type=ptp
# add area=backbone comment="LAN FILIAL" networks=<LAN_FILIAL_CIDR> passive
#
# Regras corrigidas em 30/11/2026, conforme registro:
# /ip firewall filter set [find chain=BLOCK-TELNET] chain=forward comment="BLOCK-TELNET"
# /ip firewall filter set [find chain=BLOCK-FTP] chain=forward comment="BLOCK-FTP"
#
# /ip service
# set ftp disabled=yes
# set telnet disabled=yes
# set api disabled=yes
# set api-ssl disabled=yes
#
# /system identity
# set name="Cynfra | Filial"
#
# Revisar regras e dependencias em ambiente de laboratorio antes de executar.
