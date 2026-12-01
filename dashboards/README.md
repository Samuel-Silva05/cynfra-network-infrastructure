# Dashboards Grafana — CYNFRA

Zabbix Server e Grafana hospedados no Debian da matriz, monitorando matriz e filial.

| Dashboard | JSON | Origem | Status |
|---|---|---|---|
| MikroTik | [Arquivo](CYNFRA_MikroTik_Publico.json) | Histórico de 10/11/2026 | Validação pendente |
| Antenas | [Arquivo](CYNFRA_Antenas_Publico.json) | Histórico de 25/11/2026 | Validação pendente |
| Switch | [Arquivo](CYNFRA_Switch_Publico.json) | Histórico de 10/11/2026 | Validação pendente |
| Servidores | [Arquivo](CYNFRA_Servidores_Publico.json) | Histórico de 09/11/2026 | Validação pendente |
| NOC geral | [Arquivo](CYNFRA_NOC_Candidato.json) | Novo modelo consolidado | Validação pendente |

## Importação e validação

1. Instale o plugin Zabbix compatível com sua versão do Grafana.
2. Configure o datasource Zabbix autorizado.
3. Importe cada JSON pelo menu de dashboards, selecionando o datasource correto.
4. Confira filtros de hosts, grupos, aplicações, itens, variáveis e unidades.
5. Compare valores com os dados coletados pelo Zabbix, incluindo RSSI negativo, CCQ e estados das interfaces.
6. Verifique o NOC consolidado após os quatro dashboards específicos.
7. Substitua pelos exports definitivos após homologação.

Os arquivos são versões candidatas baseadas em versões históricas; o NOC consolidado é um modelo novo. Não foram testados novamente em Grafana ativo. Imagens incorporadas, endereços internos e referências sensíveis foram omitidos quando identificados. Não publique credenciais nem URLs privadas.
