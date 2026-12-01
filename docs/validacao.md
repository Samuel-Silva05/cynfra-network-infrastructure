# CYNFRA — Testes e resultados

| Cenário | Resultado observado |
|---|---|
| Adjacências OSPF | FULL nos dois enlaces |
| Preferência da fibra | Custo 10 contra 100 do rádio |
| Failover e failback | Comutação automática e retorno demonstrados em vídeo |
| Ping matriz → filial | 6/6 respostas; 0% de perda; média 1,209 ms |
| Telnet filial → matriz | Bloqueio comprovado pelo contador de descarte |
| ICMP filial → matriz | Comunicação preservada |
| Site institucional | Página carregada; acesso pelas duas unidades informado |
| Alertas | Notificações de falha e recuperação recebidas |
| CCQ das antenas | 99% nas amostras de ambas as unidades |

## Limites da validação

Os resultados correspondem ao ambiente de laboratório. Não foram medidos o tempo exato de convergência ou a ausência de perdas durante a transição. Não constituem SLA. A falha de FTP foi observada sem confirmação conclusiva da causa; a falha HTTP no Windows da matriz também não teve causa determinada.

## Próximas evoluções

Revisar duplicidades de configuração, reforçar políticas de filtragem e administração, avaliar SNMP com autenticação robusta, proteger o site com HTTPS e medir convergência de maneira controlada.

Fonte: TCC CYNFRA atualizado em 30/11/2026, capítulos 6–8 e anexos A–D.
