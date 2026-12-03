# Ajusta las reglas de diseno del proyecto para fresadora CNC de una cara
import json, sys
path = sys.argv[1]
d = json.load(open(path, encoding="utf-8"))
r = d.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rules", {})
r.update({"min_clearance": 0.4, "min_track_width": 0.6, "min_copper_edge_clearance": 0.5,
          "min_through_hole_diameter": 0.6, "min_hole_to_hole": 0.5})
# Los pads se agrandaron a 2 mm a proposito para la fresadora: no es un error que difieran de la libreria
d["board"]["design_settings"].setdefault("rule_severities", {})["lib_footprint_mismatch"] = "ignore"
for c in d["net_settings"]["classes"]:
    if c["name"] == "Default":
        c["clearance"] = 0.4
        c["track_width"] = 0.8
json.dump(d, open(path, "w", encoding="utf-8"), indent=2)
print("reglas:", r, "| netclass Default: clearance 0.4, pista 0.8")
