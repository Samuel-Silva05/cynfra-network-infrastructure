# Dashboards Grafana

O Zabbix Server e o Grafana são hospedados no Debian da matriz, atendendo às VLANs 10 e 20. O kit de portfólio inclui um JSON adaptado do dashboard MikroTik, que ainda precisa ser enviado ao repositório.

## Importação

1. Instale o plugin Zabbix compatível com sua versão do Grafana.
2. Configure um datasource Zabbix autorizado.
3. Importe o JSON pelo menu de dashboards.
4. Selecione o datasource e ajuste os filtros de hosts, interfaces e itens.
5. Valide a coleta e os painéis no ambiente de destino.

O arquivo adaptado não foi retestado em uma instância ativa. Não publique tokens, senhas, comunidades SNMP ou URLs internas.
