# 🧭 Cynfra · Gêmeo digital de rede

Representação isométrica e interativa da infraestrutura do Cynfra. É um único arquivo HTML, com SVG e JavaScript puro, sem bibliotecas externas: [`gemeo-digital/index.html`](../gemeo-digital/index.html).

**[▶ Abrir a versão publicada](https://samuel-silva05.github.io/cynfra-network-infrastructure/gemeo-digital/)**

![Planta isométrica](../assets/gemeo-planta.png)

## Vistas

| Vista | Conteúdo |
|---|---|
| **Planta das unidades** | Matriz e filial com MikroTik, switch Cisco, host ESXi, antenas PowerBeam, fibra, rádio e trunk de VLANs |
| **ESXi e VMs** | vmnic, vSwitch0, port groups das VLANs 10 e 20, Debian (Zabbix, Grafana, site) e os dois Windows Server |

## Modos de dados

### ⬡ Simulação (padrão)
- Liga e desliga a fibra e o rádio pelos botões ou clicando nos enlaces.
- O OSPF escolhe o menor custo: fibra (10) → rádio (100) → sem rota.
- A **linha do tempo** registra cada evento de enlace, OSPF e Zabbix.
- **Reproduzir demonstração** executa sozinho o roteiro de failover e failback.

### ● Ao vivo (Zabbix 7.0)
- Consulta a API JSON-RPC do Zabbix com um token de usuário somente leitura.
- Liga cada ícone ao host do Zabbix pelo IP, de forma automática, com ajuste manual se for preciso.
- Mostra o status (respondendo ou sem resposta) e os alertas ativos com a cor da severidade.
- Com os itens `icmpping` da fibra e do rádio configurados, o estado dos enlaces segue a rede real.
- Exibe tráfego dos enlaces e sinal das antenas quando os itens são informados.

> Para o navegador não bloquear a API, publique o gêmeo no mesmo servidor do Zabbix, por exemplo em `http://10.1.0.104/gemeo/`.

## Acessos aos equipamentos

| Ativo | Ação |
|---|---|
| MikroTik (matriz e filial) | WebFig + dashboard no Grafana |
| VMware ESXi / vSwitch0 | Host Client (`/ui/`) + dashboard |
| PowerBeam M5 | Página da antena + dashboard |
| Cisco 2960-S | Página do switch + dashboard |
| Debian | Terminal SSH (simulado ou real via ttyd/Guacamole) |
| Windows Server | Área de trabalho remota: atalho `.rdp` ou Guacamole |
| Zabbix · Grafana · Site | Abrem o serviço dentro do gêmeo |

Equipamentos que proíbem ser exibidos dentro de outra página, como o ESXi, abrem pelo `cynfra-proxy.sh` no Debian (portas 8401–8407 em HTTP e 9401–9407 em HTTPS) ou em uma nova aba.

## Configuração

Em **⚙ Acessos**, os endereços são preenchidos uma única vez e ficam salvos no navegador. Para fixá-los no arquivo, use **Copiar como PRESET** e cole o resultado no lugar de `const PRESET={};`. O token do Zabbix nunca é exportado e nenhuma senha é armazenada.

## Limites

- Na versão publicada, fora do laboratório, só o modo Simulação funciona. Os IPs são da rede privada do lab.
- Os consoles SSH e RDP embutidos são simulações. A sessão real depende de um gateway web.
- O ESXi não tem monitoramento próprio no Zabbix neste projeto.
