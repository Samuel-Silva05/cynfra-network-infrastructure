#!/usr/bin/env python3
"""Instala os alertas da CYNFRA pela API do Zabbix 7.0.

Uso: python3 cynfra_alertas.py --inventory | --plan | --apply
Use --help para indicar hosts e a chave da porta crítica do switch.
"""
import argparse
import json
import os
import re
import sys
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


MATRIZ = "CYNFRA-MK-MATRIZ"
FIBRA = "cynfra.fibra.status"
RADIO = "cynfra.radio.status"
RADIO_OID = "1.3.6.1.2.1.2.2.1.8.6"
EMAIL = os.environ.get("CYNFRA_ALERT_EMAIL", "").strip()
ALIASES = {
    "matriz": (MATRIZ,),
    "filial": ("CYNFRA-MK-FILIAL",),
    "switch": ("CYNFRA-SW-CORE", "SW-01"),
    "roteador": ("CYNFRA-RT-01", "RT-01"),
    "win-matriz": ("CYNFRA-WIN-MATRIZ", "WIN-SERVER"),
    "win-filial": ("CYNFRA-WIN-FILIAL",),
    "debian": ("CYNFRA-DEBIAN", "Zabbix server"),
    "esxi": ("CYNFRA-ESXI",),
    "antena-matriz": (),
    "antena-filial": (),
    "cliente": ("WIN-CLIENT",),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Zabbix:
    def __init__(self, url, token):
        self.url = url
        self.token = token
        self.opener = build_opener(NoRedirect())

    def call(self, method, **params):
        body = json.dumps(dict(jsonrpc="2.0", id=1, method=method, params=params))
        request = Request(self.url, data=body.encode(), headers={
            "Content-Type": "application/json-rpc",
            "Authorization": "Bearer " + self.token,
        })
        try:
            with self.opener.open(request, timeout=20) as response:
                result = json.load(response)
        except (URLError, ValueError, TimeoutError) as error:
            raise RuntimeError(f"{method}: {error}") from error
        if "error" in result:
            error = result["error"]
            raise RuntimeError(f"{method}: {error.get('message')} {error.get('data', '')}")
        return result["result"]


def usable(item):
    return item and item["status"] == "0" and item["state"] == "0" and item["value_type"] in ("0", "3")


def expression_for(host, key):
    return f"/{host['host']}/{key}"


def normalize(expression):
    return re.sub(r'\s+(?=(?:[^"]*"[^"]*")*[^"]*$)', '', expression)


def get_items(api, hostid):
    return {item["key_"]: item for item in api.call(
        "item.get", hostids=[hostid],
        output=["itemid", "key_", "status", "state", "type", "value_type",
                "lastclock", "lastvalue", "snmp_oid", "interfaceid"])}


def get_triggers(api, hostid):
    return api.call(
        "trigger.get", hostids=[hostid], expandExpression=True, expandDescription=True,
        output=["triggerid", "description", "expression", "status", "priority", "recovery_mode"],
        selectItems=["itemid", "key_"])


def ids_in_filter(action):
    conditions = action.get("filter", {}).get("conditions", [])
    return {c["value"] for c in conditions
            if str(c["conditiontype"]) == "2" and str(c["operator"]) == "0"}


def direct_email(action, triggerid, user, media):
    conditions = action.get("filter", {}).get("conditions", [])
    evaluation = str(action.get("filter", {}).get("evaltype", 0))
    if (not conditions or len(ids_in_filter(action)) != len(conditions)
            or (len(conditions) > 1 and evaluation not in ("0", "2"))
            or triggerid not in ids_in_filter(action)):
        return False
    return any(str(op["operationtype"]) == "0"
               and str(op.get("opmessage", {}).get("mediatypeid", "0")) in ("0", media)
               and any(str(u["userid"]) == user for u in op.get("opmessage_usr", []))
               for op in action.get("operations", []))


def ensure_action(api, args, actions, triggerid, name):
    action_name = f"CYNFRA | E-mail | {name}"
    for action in actions:
        linked = triggerid and triggerid in ids_in_filter(action)
        if action["name"] == action_name or linked:
            if linked and action["status"] == "0" and direct_email(
                    action, triggerid, args.userid, args.mediatypeid):
                recovery = any(str(op["operationtype"]) == "11" or (
                    str(op["operationtype"]) == "0"
                    and str(op.get("opmessage", {}).get("mediatypeid", "0")) in
                    ("0", args.mediatypeid)
                    and any(str(u["userid"]) == args.userid
                            for u in op.get("opmessage_usr", [])))
                    for op in action.get("recovery_operations", []))
                status = "com recuperação" if recovery else "sem recuperação confirmada"
                print(f"    REUTILIZAR ação {action['actionid']} ({status})")
                return
    conflicts = [a["actionid"] for a in actions
                 if a["name"] == action_name or (triggerid and triggerid in ids_in_filter(a))]
    if conflicts:
        print(f"    REVISAR ação existente {', '.join(conflicts)} (filtro, destinatário ou status)")
        return
    print(f"    CRIAR ação de queda e recuperação para {EMAIL}")
    if not args.apply:
        return
    result = api.call(
        "action.create", name=action_name, eventsource=0, status=0, esc_period="1m",
        filter={"evaltype": 0, "conditions": [
            {"conditiontype": 2, "operator": 0, "value": triggerid}]},
        operations=[{
            "operationtype": 0, "esc_step_from": 1, "esc_step_to": 1,
            "opmessage_usr": [{"userid": args.userid}],
            "opmessage": {
                "default_msg": 0, "mediatypeid": args.mediatypeid,
                "subject": "[CYNFRA] FALHA - {EVENT.NAME}",
                "message": ("Equipamento: {HOST.NAME}\nProblema: {EVENT.NAME}\n"
                            "Severidade: {EVENT.SEVERITY}\nInício: {EVENT.DATE} {EVENT.TIME}"),
            },
        }],
        recovery_operations=[{
            "operationtype": 11,
            "opmessage": {
                "default_msg": 0, "subject": "[CYNFRA] RECUPERADO - {EVENT.NAME}",
                "message": ("Equipamento: {HOST.NAME}\nEvento: {EVENT.NAME}\n"
                            "Normalização: {EVENT.RECOVERY.DATE} {EVENT.RECOVERY.TIME}\n"
                            "Duração: {EVENT.DURATION}"),
            },
        }])
    print("    Ação criada:", result["actionids"][0])


def configure(api, args, actions, triggers, name, expression, priority, keys,
              related_pattern=None, known_id=None):
    exact = [t for t in triggers if
             normalize(t["expression"]) == normalize(expression) or
             (known_id and t["triggerid"] == known_id
              and keys == {i["key_"] for i in t["items"]})]
    related = [t for t in triggers if keys == {i["key_"] for i in t["items"]}
               and (t["description"] == name or
                    (related_pattern and re.search(related_pattern, t["description"], re.I)))]
    candidates = exact or related
    if candidates:
        enabled = [t for t in candidates if t["status"] == "0"]
        if len(enabled) != 1:
            print(f"  REVISAR {name}: triggers {[t['triggerid'] for t in candidates]}")
            return
        trigger = enabled[0]
        print(f"  REUTILIZAR {trigger['triggerid']} {trigger['description']} | "
              f"severidade {trigger['priority']} | {trigger['expression']}")
        if trigger["recovery_mode"] == "2":
            print("    REVISAR trigger: geração de recuperação desativada")
            return
        ensure_action(api, args, actions, trigger["triggerid"], name)
        return
    if any(t["description"] == name for t in triggers):
        print(f"  REVISAR {name}: mesmo nome com outros itens")
        return
    print(f"  CRIAR {name} | severidade {priority} | {expression}")
    triggerid = None
    if args.apply:
        result = api.call("trigger.create", description=name, expression=expression,
                          priority=priority, type=0, status=0, recovery_mode=0,
                          tags=[{"tag": "projeto", "value": "CYNFRA"}])
        triggerid = result["triggerids"][0]
        print("    Trigger criada:", triggerid)
    ensure_action(api, args, actions, triggerid, name)


def down(path):
    return f'count({path},#2,"eq",2)=2'


def links(api, args, host, items, triggers, actions):
    fibra = next((k for k in (FIBRA, "net.if.status[ifOperStatus.7]")
                  if usable(items.get(k))), None)
    radio = next((k for k in (RADIO, "net.if.status[ifOperStatus.6]")
                  if usable(items.get(k))), None)
    if fibra:
        configure(api, args, actions, triggers, "CYNFRA - PAP-FIBRA DOWN",
                  down(expression_for(host, fibra)), 4, {fibra}, r"fibra.*down|link down", "25877")
    else:
        print("  PENDENTE PAP-FIBRA: item operacional válido ausente")
    if not radio and RADIO not in items and host["host"] == MATRIZ:
        snmp = next((i for i in host["interfaces"] if i["type"] == "2" and i["main"] == "1"), None)
        if snmp:
            radio = RADIO
            print(f"  CRIAR item {RADIO} usando o OID validado {RADIO_OID}")
            if args.apply:
                obj = api.call("item.create", name="CYNFRA - PAP-RADIO: Status",
                               key_=radio, hostid=host["hostid"], interfaceid=snmp["interfaceid"],
                               type=20, value_type=3, snmp_oid=f"get[{RADIO_OID}]",
                               delay="30s", history="30d")
                print("    Item criado:", obj["itemids"][0])
    if not radio:
        print("  PENDENTE PAP-RADIO: confira o item e a interface SNMP")
        return
    path = expression_for(host, radio)
    configure(api, args, actions, triggers, "CYNFRA - PAP-RADIO DOWN", down(path),
              4, {radio}, r"r[aá]dio.*down|link down", "25880")
    if fibra:
        fiber_path = expression_for(host, fibra)
        expression = f"{down(fiber_path)} and {down(path)}"
        configure(api, args, actions, triggers, "CYNFRA - Fibra e rádio DOWN",
                  expression, 5, {fibra, radio}, r"fibra e r[aá]dio.*down")


def availability(api, args, host, role, items, triggers, actions):
    key = "icmpping"
    priority = 5 if role in ("switch", "esxi") else 4
    if role == "cliente":
        priority = 3
    if not usable(items.get(key)):
        if key in items:
            print("  PENDENTE disponibilidade: item icmpping desabilitado ou sem suporte")
            return
        interface = next((i for i in host["interfaces"] if i["main"] == "1"
                          and i["type"] in ("1", "2")), None)
        if not interface:
            print("  PENDENTE disponibilidade: host sem interface principal Agente/SNMP")
            return
        print("  CRIAR item icmpping (60s)")
        if args.apply:
            api.call("item.create", name="Disponibilidade por ICMP", key_=key,
                     hostid=host["hostid"], interfaceid=interface["interfaceid"],
                     type=3, value_type=3, delay="1m", history="7d")
    expression = f'count({expression_for(host, key)},#3,"eq",0)=3'
    configure(api, args, actions, triggers, f"CYNFRA - {host['host']} inacessível por ICMP",
              expression, priority, {key}, r"unavailable by icmp|inacess.vel.*icmp|indispon.vel.*icmp")


def metrics(api, args, host, role, items, triggers, actions):
    if role not in ("win-matriz", "win-filial", "debian"):
        return
    checks = []
    if role.startswith("win"):
        for label, keys in (
            ("CPU acima de 90%", ("system.cpu.util", "system.cpu.util[,,avg1]")),
            ("Memória acima de 90%", ("vm.memory.util", "vm.memory.size[pused]")),
        ):
            key = next((k for k in keys if usable(items.get(k))), None)
            if key:
                checks.append((label, key, "avg({path},5m)>90", 3, r"high.*utilization|alta utiliza|acima"))
            else:
                print(f"  PENDENTE {label}: item de utilização percentual ausente")
        for service, label in (("NTDS", "AD DS"), ("DNS", "DNS"),
                               ("DHCPServer", "DHCP"), ("W3SVC", "IIS")):
            keys = (f'service.info["{service}",state]', f"service.info[{service},state]")
            key = next((k for k in keys if usable(items.get(k))), None)
            if key and int(items[key]["lastclock"]) > 0 and items[key]["lastvalue"] in set("01234567"):
                checks.append((f"Serviço {label} parado", key,
                               'count({path},#2,"ne",0)=2', 4, r"not running|not in running|parado"))
            else:
                print(f"  PENDENTE {label}: se o serviço estiver instalado, confira o item service.info")
    disks = []
    for key, item in sorted(items.items()):
        match = re.fullmatch(r'vfs\.fs\.(?:dependent\.)?size\[(.+),pused\]', key)
        if not match or not usable(item):
            continue
        volume = match[1].strip('"')
        if role != "debian" or volume in ("/", "/var"):
            if volume not in disks:
                disks.append(volume)
                checks.append((f"Disco {volume} acima de 90%", key,
                               "min({path},5m)>90", 4,
                               r"(?:disk space|space is).*critical|espa.o.*cr.tico|acima"))
    if not disks:
        print("  PENDENTE disco: nenhum item percentual por volume identificado")
    if role == "debian":
        for key, label in (("net.tcp.service[http,,3000]", "Grafana na porta 3000"),
                           ("net.tcp.service[tcp,,10051]", "Zabbix Server na porta 10051")):
            if usable(items.get(key)):
                checks.append((f"{label} indisponível", key,
                               'count({path},#3,"eq",0)=3', 4, r"indispon.vel|is down"))
            else:
                print(f"  PENDENTE {label}: item {key} ausente ou sem suporte")
    for label, key, formula, priority, related in checks:
        configure(api, args, actions, triggers, f"CYNFRA - {host['host']} - {label}",
                  formula.format(path=expression_for(host, key)), priority, {key}, related)


def check_email(api, args):
    media = api.call("mediatype.get", mediatypeids=[args.mediatypeid],
                     output=["mediatypeid", "type", "status"])
    if not media or media[0]["type"] != "0" or media[0]["status"] != "0":
        raise RuntimeError("Tipo de mídia de e-mail ausente ou desabilitado")
    users = api.call("user.get", userids=[args.userid], output=["userid"],
                     selectMedias=["mediatypeid", "sendto", "active", "severity", "period"])
    for user in users:
        for dest in user.get("medias", []):
            addresses = dest["sendto"] if isinstance(dest["sendto"], list) else [dest["sendto"]]
            if (dest["mediatypeid"] == args.mediatypeid and dest["active"] == "0"
                    and EMAIL in addresses and (int(dest["severity"]) & 56) == 56):
                print(f"E-mail {EMAIL} | usuário {args.userid} | mídia {args.mediatypeid}"
                      f" | horário {dest['period']}")
                return
    raise RuntimeError("E-mail de destino sem mídia ativa para severidades Média, Alta e Desastre")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--inventory", action="store_true", help="Listar nomes técnicos, itens e triggers relevantes")
    mode.add_argument("--plan", action="store_true", help="Consultar e mostrar mudanças previstas")
    mode.add_argument("--apply", action="store_true", help="Criar configurações ausentes")
    parser.add_argument("--host", action="append", default=[], metavar="PAPEL=NOME_TECNICO",
                        help="Papéis: " + ", ".join(ALIASES))
    parser.add_argument("--switch-port-key", metavar="CHAVE", help="Chave ifOperStatus de uma porta crítica confirmada")
    parser.add_argument("--userid", default="1")
    parser.add_argument("--mediatypeid", default="1")
    args = parser.parse_args()
    overrides = {}
    for entry in args.host:
        role, sep, name = entry.partition("=")
        if not sep or role not in ALIASES or not name:
            parser.error(f"--host inválido: {entry}")
        overrides[role] = name
    token = os.environ.get("ZABBIX_TOKEN", "").strip()
    if not token:
        parser.error("Carregue ZABBIX_TOKEN nesta sessão do Debian.")
    api = Zabbix(os.environ.get("ZABBIX_URL") or
                 "http://127.0.0.1/zabbix/api_jsonrpc.php", token)
    all_hosts = api.call("host.get", output=["hostid", "host", "name", "status"],
                         selectInterfaces=["interfaceid", "type", "main"])
    if args.inventory:
        for host in all_hosts:
            print(f"\n{host['host']} | {host['name']} | ID {host['hostid']} | status {host['status']}")
            items = get_items(api, host["hostid"])
            for key, item in sorted(items.items()):
                if re.search(r'icmpping$|cynfra\.|ifOperStatus|^vfs\.fs\.|cpu\.util|vm\.memory|'
                             r'service\.info|^net\.tcp\.service', key):
                    print(f"  item {key} | status {item['status']} | estado {item['state']}")
            for t in get_triggers(api, host["hostid"]):
                print(f"  trigger {t['triggerid']} | status {t['status']} | {t['description']}")
        return

    if not EMAIL:
        parser.error("Defina CYNFRA_ALERT_EMAIL com um e-mail autorizado.")
    check_email(api, args)
    actions = api.call("action.get", output=["actionid", "name", "status"],
                       filter={"eventsource": 0}, selectFilter="extend",
                       selectOperations="extend", selectRecoveryOperations="extend")
    generic = [a["name"] for a in actions if a["status"] == "0"
               and (not ids_in_filter(a) or
                    len(ids_in_filter(a)) != len(a.get("filter", {}).get("conditions", [])))]
    if generic:
        print("Revise sobreposição com ações de escopo amplo:", ", ".join(generic))
    by_name = {h["host"]: h for h in all_hosts}
    selected = {}
    for role, aliases in ALIASES.items():
        names = (overrides[role],) if role in overrides else aliases
        candidates = [by_name[n] for n in names if n in by_name and by_name[n]["status"] == "0"]
        if len(candidates) != 1:
            print(f"PENDENTE {role}: informe um host habilitado com --host {role}=NOME_TECNICO")
            continue
        selected[role] = candidates[0]
    ids = [h["hostid"] for h in selected.values()]
    if len(ids) != len(set(ids)):
        raise RuntimeError("O mesmo host foi identificado em mais de um papel. Revise --host.")

    for role, host in selected.items():
        print(f"\n[{role}] {host['host']}")
        items = get_items(api, host["hostid"])
        triggers = get_triggers(api, host["hostid"])
        if role == "matriz":
            links(api, args, host, items, triggers, actions)
        if role == "debian":
            print("  Queda total do Debian/Zabbix: requer monitoramento externo ao servidor")
        else:
            availability(api, args, host, role, items, triggers, actions)
        metrics(api, args, host, role, items, triggers, actions)
        if role == "switch":
            key = args.switch_port_key
            if key and key.startswith("net.if.status[") and usable(items.get(key)):
                configure(api, args, actions, triggers, f"CYNFRA - {host['host']} - Uplink DOWN",
                          down(expression_for(host, key)), 4, {key}, r"link down|uplink.*down")
            else:
                print("  PENDENTE uplink: informe uma chave operacional válida com --switch-port-key")
    if args.plan:
        print("\nConsulta concluída. Para aplicar as criações listadas, use --apply com as mesmas opções.")
    else:
        print("\nExecução concluída. Consulte as linhas PENDENTE/REVISAR e o Log de ações.")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, KeyError, ValueError) as error:
        sys.exit(f"ERRO: {error}")
