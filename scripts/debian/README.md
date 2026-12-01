# Debian — observabilidade centralizada

Fonte: TCC CYNFRA atualizado em 30/11/2026, capítulos 5–6 (pp. 11–13).

O Debian está na matriz, na VLAN 10, virtualizado no VMware ESXi. Hospeda Docker, Zabbix Server, Grafana, MariaDB e o site institucional. O Zabbix 7.0.31 centraliza a coleta de ambas as unidades: oito hosts documentados, cinco via SNMP e três via Zabbix Agent. O Grafana apresenta os indicadores coletados. A coleta local do agente usa loopback.

O site institucional foi acessado por HTTP pelos servidores Windows de ambas as unidades, conforme relato da equipe e captura documentada; HTTPS não foi evidenciado.

## Limite do registro público

O TCC confirma os serviços e a arquitetura, mas não fornece um arquivo Docker Compose completo com imagens, volumes, variáveis, redes e versões. O Compose original não foi recuperado; por isso não há um arquivo de implantação aqui. Não reproduzir um ambiente de produção a partir deste registro sem validar a configuração real.

Acesse os [dashboards candidatos](../../dashboards/README.md) e a [documentação de monitoramento](../../docs/monitoramento.md).
