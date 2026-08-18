
import json,argparse
from pathlib import Path
from controlled_fixture import build_fixture
from depmap.analysis import find_service_cycles,service_blast,table_blast

ap=argparse.ArgumentParser()
ap.add_argument("--out",type=Path,default=Path("diagnostic_output"))
a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)

g,src=build_fixture()
cycles=find_service_cycles(g)
service=service_blast(g,"service-010")
table=table_blast(g,"shared.cycle_table")
report={
 "evidence_mode":"controlled_200_service_fixture",
 "services":sum(1 for n in g.nodes if n.startswith("svc:")),
 "nodes":len(g.nodes),
 "edges":len(g.edges),
 "cycles":cycles,
 "service_blast_example":service,
 "table_blast_example":table,
 "graph":g.to_dict(),
 "interpretation":"Controlled topology only. Actual graph requires live/config crawler inputs from the user's estate."
}
(a.out/"dependency_graph_report.json").write_text(json.dumps(report,indent=2))
print(json.dumps({
 "services":report["services"],"nodes":report["nodes"],"edges":report["edges"],
 "cycle_count":len(cycles),"largest_cycle_size":max((len(x) for x in cycles),default=0),
 "service_010_affected":service["affected_count"],
 "cycle_table_affected":table["affected_count"]
},indent=2))
