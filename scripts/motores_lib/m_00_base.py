"""Motor de ejemplo del contrato: cuantas loterias con datos hay."""


def _loterias(ctx):
    n = len(ctx["loterias"])
    return {"ok": n >= 3, "valor": n, "unidad": "loterias con datos", "detalle": ", ".join(sorted(ctx["loterias"]))}


MOTORES = [{"id": "base_loterias", "area": "investigacion", "nombre": "Loterias con datos cargados", "fn": _loterias}]
