# CYNFRA | Network Infrastructure & Observability

![OSPF](https://img.shields.io/badge/OSPF-Routing-0078D4)
![MikroTik](https://img.shields.io/badge/MikroTik-RouterOS-293239)
![Cisco](https://img.shields.io/badge/Cisco-Switching-049FD9)
![Zabbix](https://img.shields.io/badge/Zabbix-Monitoring-D40000)
![Grafana](https://img.shields.io/badge/Grafana-Observability-F46800)
![VMware](https://img.shields.io/badge/VMware-ESXi-607078)

Projeto de conclusão do curso Técnico em Redes de Computadores — **SENAI São Caetano do Sul**, em parceria com a **CTI Brasil** (2026).

## Visão geral

O CYNFRA demonstra, em laboratório, uma arquitetura de rede corporativa entre matriz e filial, com redundância de conectividade, segmentação lógica, segurança, virtualização e monitoramento centralizado.

## Arquitetura

```mermaid
flowchart LR
  subgraph MATRIZ["MATRIZ"]
    direction TB
    M["MikroTik — Matriz"]
    A["LAN Matriz · VLAN 10"]
    WM["Windows Server — Matriz"]
    D["Debian — Zabbix Server + Grafana"]
    M --- A
    A --- WM
    A --- D
  end

  subgraph FILIAL["FILIAL"]
    direction TB
    F["MikroTik — Filial"]
    B["LAN Filial · VLAN 20"]
    WF["Windows Server — Filial"]
    F --- B
    B --- WF
  end

  M <-->|"Fibra · OSPF custo 10"| F
  M <-->|"Rádio · OSPF custo 100"| F
  WM -.->|"Monitoramento"| D
  WF -.->|"Monitoramento remoto"| D
  M -.->|"SNMP"| D
  F -.->|"SNMP"| D
```

Diagrama lógico simplificado. O switch Cisco Catalyst e o host VMware ESXi são compartilhados pela infraestrutura física; a separação entre matriz e filial é realizada pelas VLANs 10 e 20.

| Unidade | VLAN | Máquinas virtuais | Monitoramento e visualização |
|---|---|---|---|
| Matriz | 10 | Windows Server e Debian | Zabbix e Grafana — hospedagem local no Debian |
| Filial | 20 | Windows Server | Zabbix e Grafana — serviços centralizados na matriz |

O Zabbix Server e o Grafana são hospedados exclusivamente no Debian da matriz. Ambas as unidades são monitoradas pela mesma instância centralizada do Zabbix, e seus indicadores são visualizados no Grafana. A filial não necessita de uma instância própria desses servidores. As linhas pontilhadas representam fluxos lógicos de monitoramento, não enlaces físicos.

## Principais implementações

- Roteamento dinâmico OSPF e redundância entre fibra óptica e rádio Ubiquiti PowerBeam M5.
- Segmentação lógica com VLANs 10 e 20 e switching Cisco Catalyst.
- Controle de acesso com regras de firewall e tradução de endereços.
- Virtualização VMware ESXi; serviços Windows Server (AD DS, DNS, DHCP, IIS).
- Debian, Docker, MariaDB, Zabbix e Grafana.
- Monitoramento centralizado da matriz e filial por SNMP e Zabbix Agent, dashboards operacionais no Grafana e alertas por e-mail; Zabbix Server e Grafana hospedados no Debian da matriz.

## Resultados observados

| Teste | Resultado documentado |
|---|---|
| Adjacências OSPF | FULL |
| Failover e failback | Demonstrados conforme TCC |
| Ping matriz–filial | 6/6 respostas; 0% de perda na amostra |
| Firewall | Telnet bloqueado; ICMP preservado |
| Monitoramento | 8 hosts na captura: 5 SNMP e 3 agentes |
| Rádio | CCQ de 99% nas amostras registradas |

Os resultados são de laboratório, não constituem SLA. O tempo exato de convergência não foi medido.

## Documentação e evidências

| Documento | Descrição |
|---|---|
| [Arquitetura e infraestrutura](docs/arquitetura.md) | Topologia física e lógica, OSPF, VLANs e serviços |
| [Monitoramento e observabilidade](docs/monitoramento.md) | Zabbix, Grafana, SNMP, agentes e alertas |
| [Testes e validação](docs/validacao.md) | Failover, failback, conectividade e resultados |
| [Dashboards Grafana](dashboards/README.md) | Orientações de importação e configuração |
| [Galeria de evidências](evidencias/README.md) | Capturas reais do monitoramento e dos mapas físicos |

Os cinco dashboards candidatos estão disponíveis em [Dashboards Grafana](dashboards/README.md): MikroTik, antenas, switch, servidores e NOC geral. Os arquivos ainda não foram homologados no ambiente final. A [galeria de evidências](evidencias/README.md) contém sete capturas reais do TCC. Os PDFs ainda precisam ser anexados.

## Configuração e automação

A pasta [scripts](scripts/README.md) reúne os registros públicos de RouterOS, Cisco IOS e automação Python via API Zabbix, com referências aos apêndices do TCC e instruções de validação.

| Material | Arquivo |
|---|---|
| MikroTik matriz | [matriz.rsc](scripts/mikrotik/matriz.rsc) |
| MikroTik filial | [filial.rsc](scripts/mikrotik/filial.rsc) |
| Cisco Catalyst | [switch-core.txt](scripts/cisco/switch-core.txt) |
| Alertas gerais Zabbix | [cynfra_alertas.py](scripts/zabbix/cynfra_alertas.py) |
| Alertas das antenas | [cynfra_alertas_radios_zabbix.py](scripts/zabbix/cynfra_alertas_radios_zabbix.py) |
| Debian e observabilidade | [Documentação](scripts/debian/README.md) |

Os registros de rede são referências sanitizadas, não backups completos. Os scripts Python requerem validação no ambiente de destino; o Compose original do Debian não foi recuperado.

## Evidências visuais

### MikroTik — mapa visual das portas

![Mapa visual MikroTik](evidencias/02_mikrotik_mapa_visual.png)

### Cisco Catalyst — mapa de 48 portas

![Mapa visual Cisco](evidencias/06_switch_mapa_48_portas.png)

### Antenas — matriz e filial

![Monitoramento das antenas](evidencias/03_antenas.png)

[Ver galeria completa de evidências](evidencias/README.md). As capturas correspondem ao TCC e não à homologação dos JSONs candidatos.

## Créditos

**Equipe CYNFRA:** Aleffe Lima, Emilly Linardi, Marcos Angelo, Mateus Vasconcelos, Samuel Silva e Vinicius Chiorato.

**Orientadores:** Thiago Kurimoto e Matheus Lino.

**Mentores:** Jeison Trevisan, Marcos Cheles e Will Oliveira.

**Instituições:** SENAI São Caetano do Sul e CTI Brasil.

Fonte técnica: TCC CYNFRA atualizado em 30/11/2026, capítulos 3–7 e anexos A–D.

## Divulgação responsável

Este repositório é uma apresentação acadêmica de portfólio. Não inclui credenciais, exports completos de equipamentos ou configurações de produção. Nenhuma licença de redistribuição foi presumida.
