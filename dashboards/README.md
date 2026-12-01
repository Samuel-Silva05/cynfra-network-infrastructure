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

## Correspondência com as capturas do TCC

Fonte: CYNFRA_TCC_Atualizado.pdf, 30/11/2026, Anexo B.

| Dashboard | Referência visual | Limite da versão candidata |
|---|---|---|
| MikroTik | Figuras 12 e 18–20 (p. 21, 24–25) | Dois painéis Canvas de mapa físico; validar layout e estados após importação |
| Antenas | Figuras 16–17 (p. 23–24) | Validar consultas e limiares de RSSI, CCQ e ruído |
| Servidores | Figuras 24–28 (p. 27–29) | Validar hosts, recursos e serviços |
| Switch | Figuras 29–30 (p. 30) | O JSON candidato possui uma linha de estados de 48 portas; o desenho frontal mostrado na figura 30 ainda precisa do export final |
| NOC geral | Sem captura própria confirmada | Novo modelo consolidado, não confundir com os prints históricos |

A pasta de galeria com sete capturas reais e um README de apresentação foi preparada separadamente; os PNGs ainda precisam ser enviados ao GitHub.
