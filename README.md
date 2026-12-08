<div align="center">

<img src="assets/logo.png" alt="Logo Cynfra" width="120">

# Cynfra · Infraestrutura de Rede & Observabilidade

**Rede corporativa matriz–filial com roteamento OSPF redundante, VLANs, virtualização e monitoramento centralizado, apresentada em um gêmeo digital isométrico interativo.**

<a href="https://samuel-silva05.github.io/cynfra-network-infrastructure/gemeo-digital/"><img src="https://img.shields.io/badge/▶_Abrir_o_gêmeo_digital-1f6bff?style=for-the-badge" alt="Abrir o gêmeo digital"></a>
<a href="https://www.canva.com/design/DAHb1a7v3O0/uEJpuMidlXMZ30-cZnf18w/edit"><img src="https://img.shields.io/badge/Slides_da_apresentação-00C4CC?style=for-the-badge&logo=canva&logoColor=white" alt="Slides"></a>
<a href="docs/arquitetura.md"><img src="https://img.shields.io/badge/Documentação-0b1b45?style=for-the-badge&logo=readthedocs&logoColor=white" alt="Documentação"></a>

![OSPF](https://img.shields.io/badge/OSPF-Roteamento_dinâmico-0078D4?style=flat-square)
![MikroTik](https://img.shields.io/badge/MikroTik-RouterOS_7-293239?style=flat-square&logo=mikrotik&logoColor=white)
![Cisco](https://img.shields.io/badge/Cisco-Catalyst_2960--S-1BA0D7?style=flat-square&logo=cisco&logoColor=white)
![Ubiquiti](https://img.shields.io/badge/Ubiquiti-PowerBeam_M5-0559C9?style=flat-square&logo=ubiquiti&logoColor=white)
![VMware](https://img.shields.io/badge/VMware-ESXi-607078?style=flat-square&logo=vmware&logoColor=white)
![Windows Server](https://img.shields.io/badge/Windows_Server-AD_DS_·_DNS_·_DHCP_·_IIS-0078D4?style=flat-square)
![Debian](https://img.shields.io/badge/Debian-A81D33?style=flat-square&logo=debian&logoColor=white)
![Zabbix](https://img.shields.io/badge/Zabbix-7.0-D40000?style=flat-square&logo=zabbix&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-F46800?style=flat-square&logo=grafana&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)

<sub>Projeto de conclusão do Técnico em Redes de Computadores · <b>SENAI São Caetano do Sul</b> × <b>CTI Brasil</b> · set–dez/2026</sub>

<br>

<img src="assets/failover.gif" alt="Gêmeo digital simulando a queda da fibra e o failover OSPF para o rádio" width="100%">

<sub><i>Gêmeo digital: a fibra cai, o OSPF desvia o tráfego para o rádio PTP e a rota volta à fibra quando ela se restabelece.</i></sub>

</div>

---

## 📑 Sumário

- [Visão geral](#-visão-geral)
- [Gêmeo digital interativo](#-gêmeo-digital-interativo)
- [Arquitetura](#️-arquitetura)
- [O que foi implementado](#️-o-que-foi-implementado)
- [Resultados](#-resultados)
- [Monitoramento e dashboards](#-monitoramento-e-dashboards)
- [Configurações e automação](#-configurações-e-automação)
- [Estrutura do repositório](#-estrutura-do-repositório)
- [Equipe](#-equipe)

---

## 🎯 Visão geral

O **Cynfra** reproduz em laboratório a rede de uma empresa com **duas unidades (matriz e filial)**. O desafio proposto pela CTI Brasil:

- 🔁 **Manter as unidades conectadas mesmo com falha de enlace**: fibra óptica como rota principal e rádio PTP como contingência, com OSPF.
- 🧩 **Segmentar a rede** com VLANs e centralizar os serviços em um único host de virtualização.
- 📏 **Validar MTU de 2000 bytes** nos enlaces ponto a ponto, testando fragmentação e perda.
- 🔒 **Restringir a gerência** dos equipamentos e bloquear protocolos inseguros.
- 📊 **Monitorar tudo de forma centralizada**, com dashboards e alertas.
- ♻️ **Criar um modelo reutilizável** para futuras unidades.

---

## 🧭 Gêmeo digital interativo

O ponto alto do projeto é um **gêmeo digital isométrico** da infraestrutura, feito em HTML, SVG e JavaScript puro, sem dependências. Ele funciona como um painel único para o técnico.

<table>
<tr>
<td width="50%"><img src="assets/gemeo-planta.png" alt="Planta isométrica da matriz e da filial"></td>
<td width="50%"><img src="assets/gemeo-vms.png" alt="Vista do ESXi e das máquinas virtuais"></td>
</tr>
<tr>
<td align="center"><sub><b>Planta das unidades</b> · equipamentos, enlaces e VLANs</sub></td>
<td align="center"><sub><b>ESXi e VMs</b> · vSwitch0, port groups e serviços</sub></td>
</tr>
</table>

| Recurso | Descrição |
|---|---|
| 🗺️ **Duas vistas isométricas** | Planta física da matriz e da filial, e a vista lógica do ESXi com vSwitch0 e as 3 VMs |
| 🔀 **Simulação de OSPF** | Derrube a fibra ou o rádio e veja a rota mudar (custo 10 × 100), com linha do tempo de eventos |
| ▶️ **Demonstração guiada** | Roteiro automático de failover e failback em ~40 segundos |
| 🖱️ **Ativos clicáveis** | Cada equipamento abre a página real: WebFig do MikroTik, ESXi, PowerBeam, switch Cisco, Zabbix e Grafana |
| 🖥️ **Consoles** | SSH no Debian e RDP nos Windows Server (simulados, ou reais via Guacamole/ttyd) |
| 🟢 **Modo ao vivo** | Integração com a **API do Zabbix 7.0**: status dos hosts, alertas por severidade e estado real dos enlaces |
| 📈 **Painéis do Grafana** | Dashboards por equipamento e painéis incorporados na página |
| 💾 **Configuração única** | Endereços salvos no navegador ou fixados no arquivo, sem guardar senhas |

> **[▶ Abrir o gêmeo digital](https://samuel-silva05.github.io/cynfra-network-infrastructure/gemeo-digital/)**. Fora do laboratório ele roda no modo **Simulação**. O modo ao vivo e os acessos aos equipamentos exigem a rede do lab. Detalhes em [docs/gemeo-digital.md](docs/gemeo-digital.md).

---

## 🏗️ Arquitetura

```mermaid
flowchart LR
  subgraph MATRIZ["MATRIZ · LAN 10.1.0.0/24 · VLAN 10"]
    direction TB
    RM["MikroTik RB760iGS · Matriz"]
    SW["Cisco Catalyst WS-C2960S-48TD-L"]
    ESX["VMware ESXi"]
    DEB["Debian · Zabbix, Grafana, MariaDB, Site"]
    WM["Windows Server Matriz · AD DS, DNS, DHCP, IIS"]
    WF["Windows Server Filial · DNS, DHCP, IIS · VLAN 20"]
    RM ---|"VLAN 10"| SW
    SW ---|"Trunk 802.1Q · VLANs 10 e 20"| ESX
    ESX --- DEB
    ESX --- WM
    ESX --- WF
  end

  subgraph FILIAL["FILIAL · LAN 10.2.0.0/24 · VLAN 20"]
    RF["MikroTik RB760iGS · Filial"]
  end

  RM <-->|"Fibra óptica · OSPF custo 10 · principal"| RF
  RM <-->|"Rádio PowerBeam M5 · OSPF custo 100 · contingência"| RF
  RF ---|"VLAN 20"| SW

  classDef rt fill:#0b1b45,stroke:#36d1ff,color:#e8f0ff
  classDef sw fill:#0b1b45,stroke:#1BA0D7,color:#e8f0ff
  classDef vm fill:#101a33,stroke:#9b8cff,color:#e8f0ff
  classDef mon fill:#2a0d10,stroke:#D40000,color:#ffe8e8
  class RM,RF rt
  class SW,ESX sw
  class WM,WF vm
  class DEB mon
  linkStyle 5 stroke:#36d1ff,stroke-width:3px
  linkStyle 6 stroke:#ffc36b,stroke-width:2px,stroke-dasharray:6 4
  linkStyle 1 stroke:#ff5fb8,stroke-width:2px
```

| Unidade | VLAN | Rede | Gateway | Servidores |
|---|:---:|---|---|---|
| **Matriz** | 10 | `10.1.0.0/24` | `10.1.0.1` | Windows Server (AD DS, DNS, DHCP, IIS) · Debian (Zabbix, Grafana) |
| **Filial** | 20 | `10.2.0.0/24` | `10.2.0.1` | Windows Server (DNS, DHCP, IIS), virtualizado no ESXi da matriz |

| Enlace WAN | Rede | Custo OSPF | Papel |
|---|---|:---:|---|
| 🟦 Fibra óptica | `10.2.10.0/30` | **10** | Rota principal |
| 🟨 Rádio PTP (PowerBeam M5) | `10.1.10.0/29` | **100** | Contingência automática |

**Switch Cisco:** portas 1–23 na VLAN 10 · porta 24 em trunk para o ESXi · portas 25–48 na VLAN 20.

📄 Mais detalhes em [docs/arquitetura.md](docs/arquitetura.md).

---

## ⚙️ O que foi implementado

<table>
<tr>
<td valign="top" width="50%">

**🌐 Rede e roteamento**
- OSPF com fibra principal e rádio de contingência
- Enlaces ponto a ponto com MTU 2000
- VLANs 10 e 20 com trunk 802.1Q
- Firewall e NAT nos MikroTik
- Telnet, FTP e API desativados nos roteadores

</td>
<td valign="top" width="50%">

**🖥️ Servidores e observabilidade**
- Virtualização com VMware ESXi
- Windows Server: AD DS, DNS, DHCP e IIS
- Debian com Docker, MariaDB e site institucional
- Zabbix 7.0 via SNMP e Zabbix Agent
- Dashboards no Grafana e alertas por e-mail

</td>
</tr>
</table>

---

## 📊 Resultados

| Teste | Resultado |
|---|---|
| ✅ Adjacências OSPF | **FULL** nos dois enlaces |
| ✅ Failover e failback | Comutação automática fibra → rádio → fibra demonstrada |
| ✅ Ping matriz ↔ filial | **6/6** respostas · **0% de perda** · média **1,209 ms** |
| ✅ Firewall | Telnet bloqueado com ICMP preservado |
| ✅ Monitoramento | **8 hosts** no Zabbix (5 SNMP e 3 agentes) |
| ✅ Rádio | CCQ de **99%** nas amostras das duas unidades |
| ✅ Gêmeo digital | Modo ao vivo integrado ao Zabbix 7.0, testado no laboratório |

<details>
<summary><b>Limites da validação</b></summary>

<br>

Resultados de laboratório: não constituem SLA. O tempo exato de convergência do OSPF e a ausência de perdas durante a transição não foram medidos. O ESXi não tem monitoramento próprio no Zabbix. Veja [docs/validacao.md](docs/validacao.md).

</details>

<p align="center"><img src="assets/gemeo-failover-radio.png" alt="Gêmeo digital com a fibra indisponível e o tráfego pelo rádio" width="85%"></p>

---

## 📈 Monitoramento e dashboards

O Debian da matriz centraliza o **Zabbix Server** e o **Grafana** e monitora as duas unidades: MikroTik, antenas e switch por SNMP, e servidores pelo Zabbix Agent.

| Dashboard | Indicadores | JSON |
|---|---|---|
| 🛜 MikroTik | Disponibilidade, interfaces, tráfego e recursos | [abrir](dashboards/CYNFRA_MikroTik_Publico.json) |
| 📡 Antenas | RSSI, CCQ, ruído e qualidade do enlace | [abrir](dashboards/CYNFRA_Antenas_Publico.json) |
| 🔌 Switch | Mapa visual das 48 portas e indicadores | [abrir](dashboards/CYNFRA_Switch_Publico.json) |
| 🖥️ Servidores | CPU, memória, disco e serviços | [abrir](dashboards/CYNFRA_Servidores_Publico.json) |
| 🧭 NOC geral | Visão consolidada | [abrir](dashboards/CYNFRA_NOC_Candidato.json) |

<table>
<tr>
<td width="50%"><img src="evidencias/02_mikrotik_mapa_visual.png" alt="Mapa visual do MikroTik"></td>
<td width="50%"><img src="evidencias/03_antenas.png" alt="Monitoramento das antenas"></td>
</tr>
<tr>
<td align="center"><sub>MikroTik · mapa visual das portas</sub></td>
<td align="center"><sub>Antenas · RSSI, CCQ e ruído</sub></td>
</tr>
<tr>
<td width="50%"><img src="evidencias/06_switch_mapa_48_portas.png" alt="Mapa de 48 portas do switch"></td>
<td width="50%"><img src="evidencias/07_enlaces.png" alt="Enlaces de fibra e rádio"></td>
</tr>
<tr>
<td align="center"><sub>Cisco · mapa de 48 portas</sub></td>
<td align="center"><sub>Enlaces · fibra e rádio</sub></td>
</tr>
</table>

📄 [docs/monitoramento.md](docs/monitoramento.md) · [Guia de importação dos dashboards](dashboards/README.md) · [Galeria completa de evidências](evidencias/README.md)

---

## 🛠️ Configurações e automação

| Material | Arquivo |
|---|---|
| MikroTik · matriz | [`scripts/mikrotik/matriz.rsc`](scripts/mikrotik/matriz.rsc) |
| MikroTik · filial | [`scripts/mikrotik/filial.rsc`](scripts/mikrotik/filial.rsc) |
| Cisco Catalyst | [`scripts/cisco/switch-core.txt`](scripts/cisco/switch-core.txt) |
| Alertas gerais (API do Zabbix) | [`scripts/zabbix/cynfra_alertas.py`](scripts/zabbix/cynfra_alertas.py) |
| Alertas das antenas | [`scripts/zabbix/cynfra_alertas_radios_zabbix.py`](scripts/zabbix/cynfra_alertas_radios_zabbix.py) |
| Debian e serviços | [`scripts/debian/README.md`](scripts/debian/README.md) |

> As configurações são trechos de referência sanitizados, não backups completos. Revise antes de aplicar em qualquer ambiente. Veja [scripts/README.md](scripts/README.md).

---

## 📁 Estrutura do repositório

```text
cynfra-network-infrastructure/
├── gemeo-digital/     → gêmeo digital interativo (index.html)
├── docs/              → arquitetura, monitoramento, validação e gêmeo digital
├── dashboards/        → JSONs do Grafana e guia de importação
├── scripts/           → MikroTik, Cisco, automação Zabbix e Debian
├── evidencias/        → capturas reais do laboratório
└── assets/            → logo, capturas e animação do README
```

---

## 👥 Equipe

<div align="center">

| Função | Integrantes |
|---|---|
| 🛠️ **Development Team** | Aleffe Lima · Marcos Angelo · Mateus Vasconcelos · **Samuel Silva** |
| 🧭 **Scrum Master** | Emilly Linardi |
| 🎯 **Product Owner** | Vinicius Chiorato |
| 🎓 **Orientadores** | Thiago Kurimoto · Matheus Lino |
| 🤝 **Mentores** | Jeison Trevisan · Marcos Cheles · Will Oliveira |

**SENAI São Caetano do Sul** · **CTI Brasil** (empresa proponente e mentora)

</div>

---

<sub>🔐 <b>Divulgação responsável:</b> repositório acadêmico de portfólio. Não contém credenciais, comunidades SNMP, tokens ou exports completos de equipamentos. Os endereços exibidos são do laboratório (faixas privadas RFC 1918). Fonte técnica: TCC Cynfra, atualizado em 30/11/2026.</sub>
