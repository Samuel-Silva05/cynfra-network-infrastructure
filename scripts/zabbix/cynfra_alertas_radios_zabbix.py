#!/usr/bin/env python3
"""Cria triggers e uma ação de e-mail para as PowerBeam Matriz e Filial.

Requer Python 3 e um token de API do Zabbix com privilégios de Super admin.
Execute sem argumentos para conferir o plano ou com --apply para configurar.
"""

import argparse
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_URL = "http://127.0.0.1/zabbix/api_jsonrpc.php"
DEFAULT_EMAIL = os.environ.get("CYNFRA_ALERT_EMAIL", "").strip()
ACTION_NAME = "CYNFRA | E-mail | Alertas das antenas Matriz e Filial"
TAG_NAME = "cynfra_alerta_radio"
TAG_VALUE = "matriz_filial_powerbeam"

ANTENNAS = (
    {"label": "MATRIZ", "ip": os.environ.get("CYNFRA_RADIO_MATRIZ_IP", ""), "visible": "CYNFRA | Rádio Matriz"},
    {"label": "FILIAL", "ip": os.environ.get("CYNFRA_RADIO_FILIAL_IP", ""), "visible": "CYNFRA | Rádio Filial"},
)

ITEM_KEYS = ("radio.signal.rx", "radio.ccq", "radio.noise.floor")

PROBLEM_SUBJECT = "[CYNFRA] PROBLEMA {TRIGGER.SEVERITY}: {EVENT.NAME}"
PROBLEM_BODY = (
    "Alerta de radioenlace CYNFRA\n\n"
    "Antena: {HOST.NAME}\n"
    "Problema: {EVENT.NAME}\n"
    "Severidade: {TRIGGER.SEVERITY}\n"
    "Ultima leitura: {ITEM.LASTVALUE1}\n"
    "Data/hora: {EVENT.DATE} {EVENT.TIME}\n"
    "Evento: {EVENT.ID}\n"
)
RECOVERY_SUBJECT = "[CYNFRA] NORMALIZADO: {EVENT.NAME}"
RECOVERY_BODY = (
    "O radioenlace voltou a uma condicao normal.\n\n"
    "Antena: {HOST.NAME}\n"
    "Alerta: {EVENT.NAME}\n"
    "Ultima leitura: {ITEM.LASTVALUE1}\n"
    "Recuperacao: {EVENT.RECOVERY.DATE} {EVENT.RECOVERY.TIME}\n"
    "Evento: {EVENT.ID}\n"
)


class ZabbixAPI:
    def __init__(self, url, token):
        self.url = url
        self.token = token
        self.request_id = 0

    def call(self, method, params=None):
        self.request_id += 1
        payload = json.dumps(
            {"jsonrpc": "2.0", "method": method, "params": params or {}, "id": self.request_id}
        ).encode("utf-8")
        request = Request(
            self.url,
            data=payload,
            headers={
                "Content-Type": "application/json-rpc",
                "Authorization": f"Bearer {self.token}",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=25) as response:
                data = json.load(response)
        except HTTPError as exc:
            raise RuntimeError(f"API Zabbix retornou HTTP {exc.code} em {method}") from exc
        except (URLError, TimeoutError, ValueError) as exc:
            raise RuntimeError(f"Falha na conexao/API Zabbix em {method}: {exc}") from exc

        if "error" in data:
            error = data["error"]
            raise RuntimeError(
                f"Zabbix {method}: {error.get('message')} "
                f"({error.get('code')}). {error.get('data', '')}"
            )
        if "result" not in data:
            raise RuntimeError(f"Resposta inesperada da API no metodo {method}")
        return data["result"]


def resolve_antennas(api):
    hosts = api.call(
        "host.get",
        {"output": ["hostid", "host", "name", "status"],
         "selectInterfaces": ["ip", "type", "main"]},
    )
    resolved = []
    for antenna in ANTENNAS:
        candidates = [
            host for host in hosts
            if host["name"] == antenna["visible"]
            or host["host"] == antenna["visible"]
            or any(
                antenna["ip"] and interface["ip"] == antenna["ip"] and str(interface["type"]) == "2"
                for interface in host.get("interfaces", [])
            )
        ]
        if len(candidates) != 1:
            raise RuntimeError(
                f"{antenna['label']}: esperado exatamente um host no Zabbix "
                f"(nome {antenna['visible']!r} ou SNMP {antenna['ip']}). "
                f"Encontrados: {[host['host'] for host in candidates]}"
            )

        host = candidates[0]
        if str(host["status"]) != "0":
            raise RuntimeError(f"Host {host['name']} esta desabilitado no Zabbix")

        items = api.call(
            "item.get",
            {"hostids": [host["hostid"]], "filter": {"key_": list(ITEM_KEYS)},
             "output": ["itemid", "key_", "name", "status", "state", "value_type"]},
        )
        keys_found = set()
        for item in items:
            key = item["key_"]
            if key in keys_found:
                raise RuntimeError(f"Chave duplicada no host {host['host']}: {key}")
            keys_found.add(key)
            if str(item["status"]) != "0" or str(item["value_type"]) not in ("0", "3"):
                raise RuntimeError(
                    f"Item {key} em {host['name']} precisa estar ativo e ser numerico"
                )

        missing = set(ITEM_KEYS) - keys_found
        if missing:
            raise RuntimeError(
                f"Host {host['name']} esta sem os itens {sorted(missing)}. "
                "Confira as chaves em Coleta de dados > Hosts > Itens."
            )
        resolved.append((antenna, host))
    if resolved[0][1]["hostid"] == resolved[1][1]["hostid"]:
        raise RuntimeError("Matriz e Filial foram resolvidas para o mesmo host")
    return resolved


def resolve_email(api, email):
    media_types = api.call(
        "mediatype.get", {"output": ["mediatypeid", "name", "type", "status"]}
    )
    enabled_email_types = {
        str(media["mediatypeid"]): media
        for media in media_types
        if str(media["type"]) == "0" and str(media["status"]) == "0"
    }
    users = api.call(
        "user.get",
        {"output": ["userid", "username", "name", "surname"],
         "selectMedias": ["mediatypeid", "sendto", "active", "severity", "period"]},
    )
    recipients = []
    for user in users:
        for medium in user.get("medias", []):
            addresses = medium.get("sendto", [])
            if isinstance(addresses, str):
                addresses = [addresses]
            if any(address.strip().casefold() == email.casefold() for address in addresses):
                if str(medium["active"]) != "0":
                    raise RuntimeError(f"Midia de {email} esta desabilitada para {user['username']}")
                media_id = str(medium["mediatypeid"])
                if media_id not in enabled_email_types:
                    raise RuntimeError(
                        f"A midia de {email} usa um tipo de e-mail desabilitado/inexistente"
                    )
                # Warning (4), Average (8) e High (16).
                required_severities = 4 | 8 | 16
                if int(medium.get("severity", 63)) & required_severities != required_severities:
                    raise RuntimeError(
                        f"{email}: habilite as severidades Aviso, Media e Alta "
                        f"na midia do usuario {user['username']}"
                    )
                recipients.append((user, enabled_email_types[media_id], medium))

    if not recipients:
        raise RuntimeError(
            f"Nenhum usuario com midia Email ativa para {email}. "
            "Verifique Usuarios > Midias e use um token de Super admin."
        )
    if len(recipients) > 1:
        raise RuntimeError(
            "Endereco encontrado em mais de uma midia. "
            f"Revise as duplicidades de {email} em Usuarios > Midias."
        )
    return recipients[0]


def trigger_definitions(antenna, host):
    prefix = f"CYNFRA | RADIO {antenna['label']}"
    host_key = host["host"]
    signal = f"/{host_key}/radio.signal.rx"
    ccq = f"/{host_key}/radio.ccq"
    noise = f"/{host_key}/radio.noise.floor"
    tag = [{"tag": TAG_NAME, "value": TAG_VALUE}]

    return [
        {
            "description": f"{prefix} | Sem coleta SNMP por 5 minutos",
            "expression": f"nodata({signal},5m)=1",
            "priority": 4,
            "tags": tag,
            "status": 0,
        },
        {
            "description": f"{prefix} | Sinal fraco (abaixo de -75 dBm)",
            "expression": f"max({signal},5m)<-75",
            "recovery_mode": 1,
            "recovery_expression": f"min({signal},5m)>-70",
            "priority": 3,
            "tags": tag,
            "status": 0,
        },
        {
            "description": f"{prefix} | CCQ baixo (abaixo de 80%)",
            "expression": f"max({ccq},5m)<80",
            "recovery_mode": 1,
            "recovery_expression": f"min({ccq},5m)>90",
            "priority": 3,
            "tags": tag,
            "status": 0,
        },
        {
            "description": f"{prefix} | Ruido elevado (acima de -90 dBm)",
            "expression": f"min({noise},5m)>-90",
            "recovery_mode": 1,
            "recovery_expression": f"max({noise},5m)<-95",
            "priority": 2,
            "tags": tag,
            "status": 0,
        },
    ]


def action_definition(user, media_type):
    def operation(subject, message):
        return {
            "operationtype": 0,
            "opmessage_usr": [{"userid": user["userid"]}],
            "opmessage": {
                "default_msg": 0,
                "mediatypeid": media_type["mediatypeid"],
                "subject": subject,
                "message": message,
            },
        }

    return {
        "name": ACTION_NAME,
        "eventsource": 0,
        "status": 0,
        "filter": {
            "evaltype": 0,
            "conditions": [
                {"conditiontype": 26, "operator": 0,
                 "value": TAG_NAME, "value2": TAG_VALUE}
            ],
        },
        "operations": [operation(PROBLEM_SUBJECT, PROBLEM_BODY)],
        "recovery_operations": [operation(RECOVERY_SUBJECT, RECOVERY_BODY)],
    }


def run(api, apply_changes, email):
    resolved = resolve_antennas(api)
    user, media_type, user_media = resolve_email(api, email)
    if user_media.get("period") not in (None, "", "1-7,00:00-24:00"):
        print(f"ATENCAO: horario da midia limitado a {user_media['period']}")

    definitions = []
    for antenna, host in resolved:
        print(f"\n{antenna['label']}: {host['name']} | host tecnico: {host['host']} | IP: {antenna['ip']}")
        definitions.extend((host["hostid"], item) for item in trigger_definitions(antenna, host))

    existing = api.call(
        "trigger.get",
        {"hostids": [host["hostid"] for _, host in resolved],
         "filter": {"description": [item["description"] for _, item in definitions]},
         "output": ["triggerid", "description"], "selectHosts": ["hostid"]},
    )
    triggers_by_host_and_name = {}
    for trigger in existing:
        for host in trigger.get("hosts", []):
            identifier = (host["hostid"], trigger["description"])
            if identifier in triggers_by_host_and_name:
                raise RuntimeError(f"Trigger duplicado no Zabbix: {identifier}")
            triggers_by_host_and_name[identifier] = trigger["triggerid"]

    actions = api.call(
        "action.get",
        {"filter": {"name": ACTION_NAME}, "output": ["actionid", "name", "eventsource"]},
    )
    if len(actions) > 1 or (actions and str(actions[0]["eventsource"]) != "0"):
        raise RuntimeError(f"Acao {ACTION_NAME!r} ambigua ou com origem incorreta")

    print(f"\nDestino: {email} (usuario {user['username']}, midia {media_type['name']})")
    print("Triggers para Matriz e Filial:")
    for hostid, definition in definitions:
        trigger_id = triggers_by_host_and_name.get((hostid, definition["description"]))
        print(f"  {'ATUALIZAR' if trigger_id else 'CRIAR   '} {definition['description']}")
    print(f"Acao de e-mail: {'ATUALIZAR' if actions else 'CRIAR'} {ACTION_NAME}")

    if not apply_changes:
        print("\nPlano concluido. Execute com --apply para gravar as configuracoes.")
        return

    for hostid, definition in definitions:
        trigger_id = triggers_by_host_and_name.get((hostid, definition["description"]))
        if trigger_id:
            api.call("trigger.update", {"triggerid": trigger_id, **definition})
            print(f"Atualizado trigger {trigger_id}: {definition['description']}")
        else:
            created = api.call("trigger.create", definition)
            print(f"Criado trigger {created['triggerids'][0]}: {definition['description']}")

    action = action_definition(user, media_type)
    if actions:
        del action["eventsource"]  # Eventsource is immutable in action.update.
        action["actionid"] = actions[0]["actionid"]
        api.call("action.update", action)
        print(f"Atualizada acao de e-mail {action['actionid']}")
    else:
        created = api.call("action.create", action)
        print(f"Criada acao de e-mail {created['actionids'][0]}")
    print("\nConfiguracao finalizada. Verifique Alertas > Acoes e Alertas > Historico de acoes.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Grava triggers e a acao de e-mail")
    parser.add_argument("--email", default=DEFAULT_EMAIL, help="E-mail cadastrado no usuario Zabbix")
    args = parser.parse_args()
    if not args.email.strip():
        parser.error("Informe --email ou defina CYNFRA_ALERT_EMAIL.")

    token = os.environ.get("ZABBIX_TOKEN")
    if not token:
        parser.error("Defina ZABBIX_TOKEN com um token de API de Super admin")
    url = os.environ.get("ZABBIX_URL", DEFAULT_URL)
    try:
        run(ZabbixAPI(url, token), args.apply, args.email.strip())
    except RuntimeError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
