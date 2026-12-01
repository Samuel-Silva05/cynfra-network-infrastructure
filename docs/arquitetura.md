# CYNFRA — Arquitetura e infraestrutura

Projeto acadêmico desenvolvido no SENAI São Caetano do Sul, em parceria com a CTI Brasil, em 2026.

## Topologia física e lógica

Dois MikroTik RB760iGS interligam matriz e filial por fibra óptica (principal) e rádio Ubiquiti PowerBeam M5 (contingência). O Cisco Catalyst WS-C2960S-48TD-L centraliza as VLANs e conecta o host VMware ESXi por um trunk 802.1Q. Não há VLAN dedicada de gerenciamento no switch.

```mermaid
flowchart TB
  M["MikroTik Matriz"] <-->|"Fibra · custo 10"| F["MikroTik Filial"]
  M <-->|"Rádio · custo 100"| F
  M ---|"VLAN 10"| S["Cisco Catalyst 2960-S"]
  F ---|"VLAN 20"| S
  S ---|"Trunk 802.1Q · VLANs 10 e 20"| E["VMware ESXi"]
  E --- WM["Windows Server Matriz · VLAN 10"]
  E --- D["Debian Matriz · VLAN 10"]
  E --- WF["Windows Server Filial · VLAN 20"]
  D --- Z["Zabbix Server + Grafana"]
  WM -. Monitoramento .-> Z
  WF -. Monitoramento .-> Z
  M -. SNMP .-> Z
  F -. SNMP .-> Z
```

## Servidores e serviços

| Unidade | Sistema | Serviços |
|---|---|---|
| Matriz | Windows Server | AD DS, DNS, DHCP, IIS |
| Matriz | Debian | Docker, MariaDB, Zabbix Server, Grafana, site institucional |
| Filial | Windows Server | DNS, DHCP, IIS |

O Zabbix Server e o Grafana são hospedados no Debian da matriz e atendem as duas unidades. O Windows Server da filial substituiu o Windows Client inicialmente previsto.

## Roteamento

| Parâmetro | Fibra | Rádio |
|---|---|---|
| Protocolo | OSPF | OSPF |
| Tipo | Ponto a ponto | Ponto a ponto |
| Custo | 10 | 100 |
| Função | Principal | Contingência |

## Segurança

Foram implementados controles específicos de firewall, restrições de acesso, SNMP somente leitura no switch e NAT. O teste documentado comprovou o bloqueio de Telnet com ICMP preservado. Não se afirma implementação integral de Zero Trust.

Fonte: TCC CYNFRA atualizado em 30/11/2026, capítulos 3–5. Endereços, credenciais e exports completos foram omitidos na versão pública.
