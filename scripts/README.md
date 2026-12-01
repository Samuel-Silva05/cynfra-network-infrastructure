# CYNFRA | Configuração e automação

Referências públicas do projeto acadêmico desenvolvido no SENAI em parceria com CTI Brasil. Base: TCC atualizado de 30/11/2026, apêndices A–C, e scripts Python originais do acervo.

| Arquivo | Origem e escopo |
|---|---|
| [MikroTik matriz](mikrotik/matriz.rsc) | Export de 27/11/2026, apêndice A, pp. 46–49: interfaces, OSPF, firewall e NAT |
| [MikroTik filial](mikrotik/filial.rsc) | Export de 27/11 e correção de 30/11/2026, apêndice B, pp. 50–52 |
| [Cisco switch core](cisco/switch-core.txt) | Running-config de 30/11/2026, apêndice C: VLANs 10 e 20, trunk Gi1/0/24, SNMP |
| [Alertas gerais](zabbix/cynfra_alertas.py) | Script histórico de automação via API Zabbix 7.0 |
| [Alertas de rádio](zabbix/cynfra_alertas_radios_zabbix.py) | Script histórico de 27/11/2026 |
| [Debian e serviços](debian/README.md) | Registro documental dos serviços; TCC, capítulos 5–6 |

## Segurança e reprodução

Os arquivos RouterOS são trechos comentados, não exports completos executáveis. O arquivo Cisco resume as configurações individuais das portas em intervalos; revise antes de aplicar. Credenciais, identificadores, endereços internos e configurações sensíveis foram omitidos. O export da filial antecede a correção das chains de firewall, registrada separadamente em 30/11.

## Automação Zabbix

Requer Python 3 e acesso autorizado à API Zabbix. Configure ZABBIX_URL, ZABBIX_TOKEN e CYNFRA_ALERT_EMAIL localmente. Para o script de rádio, os IPs opcionais são CYNFRA_RADIO_MATRIZ_IP e CYNFRA_RADIO_FILIAL_IP. Nunca registre os valores privados no Git.

- Script geral: consulte `--help`, use `--inventory` para inventário e `--plan` para revisão. Ajuste os nomes dos hosts e IDs de usuário/mídia conforme o ambiente.
- Script de rádio: sem `--apply`, apenas apresenta o plano após consultar a API.
- Use `--apply` somente após revisão e autorização. Valide os itens, expressões, severidades e ações de recuperação.

Os scripts Python preservam a lógica histórica com adaptações para publicação; não foram retestados contra a instância ativa. As versões finais dos exports devem ser comparadas com os registros do laboratório.
