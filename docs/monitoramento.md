# CYNFRA — Network Operations

## Arquitetura de observabilidade

O Debian da matriz hospeda o Zabbix Server e o Grafana, centralizando a coleta e a visualização da matriz e da filial. O Zabbix utiliza SNMP e Zabbix Agent; o Grafana apresenta dashboards operacionais.

| Ativos | Quantidade | Coleta |
|---|---:|---|
| Roteadores MikroTik | 2 | SNMP |
| Switch Cisco | 1 | SNMP |
| Antenas PowerBeam M5 | 2 | SNMP |
| Windows Server | 2 | Zabbix Agent |
| Debian / Zabbix Server | 1 | Zabbix Agent |

Total documentado: 8 hosts. Disponibilidade do agente não equivale a ausência de incidentes.

## Dashboards

- Roteadores: disponibilidade, interfaces, tráfego e recursos.
- Antenas: RSSI, CCQ, ruído e qualidade do enlace.
- Switch: mapa visual de portas e indicadores.
- Servidores: CPU, memória, armazenamento e serviços.

## Alertas

O Zabbix possui ações de notificação por e-mail para falhas de enlaces, interfaces, indisponibilidade, qualidade de rádio, recursos e serviços Windows. Foram registrados recebimentos de alertas de queda e recuperação.

As capturas originais serão disponibilizadas após revisão e upload. O intervalo de atualização exibido pelo Grafana não representa necessariamente o intervalo de coleta.

Fonte: TCC CYNFRA atualizado em 30/11/2026, capítulo 6 e anexos B–C.
