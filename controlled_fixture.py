
import random,json
from depmap.graph import DependencyGraph
from depmap.crawlers import *

def build_fixture(seed=7,n=200):
    rng=random.Random(seed)
    services=[f"service-{i:03d}" for i in range(n)]
    teams=[f"team-{i:02d}" for i in range(12)]
    configs=[]
    for i,s in enumerate(services):
        calls=[]
        # Mostly acyclic lower-index dependencies.
        for _ in range(rng.randint(0,3)):
            if i>0:
                calls.append(services[rng.randrange(i)])
        configs.append({
          "service":s,"team":teams[i%12],
          "calls":sorted(set(calls)),
          "publishes":[f"events-{i%25}"] if i%4==0 else [],
          "subscribes":[f"events-{(i-4)%25}"] if i%5==0 else [],
          "db_reads":[f"shared.table_{i%30}"] if i%3==0 else [],
          "db_writes":[f"shared.table_{i%30}"] if i%7==0 else [],
          "source":f"repos/{s}/service.yaml"
        })
    # Seed a clear service cycle through mixed modalities.
    # 010 calls 011, 011 publishes a topic consumed by 012, 012 writes table read by 010.
    for c in configs:
        if c["service"]=="service-010":c["calls"].append("service-011");c["db_reads"].append("shared.cycle_table")
        if c["service"]=="service-011":c["publishes"].append("cycle-topic")
        if c["service"]=="service-012":c["subscribes"].append("cycle-topic");c["db_writes"].append("shared.cycle_table")

    routes=[{"path":f"/api/{s}/*","service":s,"method":"ANY"} for s in services if int(s[-3:])%4==0]
    topics=[]
    for i in range(25):
        topics.append({"topic":f"events-{i}",
                       "publishers":[s for s in services if int(s[-3:])%25==i and int(s[-3:])%4==0][:5],
                       "consumers":[s for s in services if (int(s[-3:])-4)%25==i and int(s[-3:])%5==0][:5]})
    topics.append({"topic":"cycle-topic","publishers":["service-011"],"consumers":["service-012"]})

    tables=[]
    for i in range(30):
        name=f"shared.table_{i}"
        tables.append({"table":name,
          "writers":[s for s in services if int(s[-3:])%30==i and int(s[-3:])%7==0],
          "readers":[s for s in services if int(s[-3:])%30==i and int(s[-3:])%3==0]})
    tables.append({"table":"shared.cycle_table","writers":["service-012"],"readers":["service-010"]})

    env=[]
    for i,s in enumerate(services):
        e={}
        if i>=3 and i%13==0:
            dep=services[i-3].upper().replace("-","_")
            e[dep+"_SERVICE_URL"]="http://internal"
        env.append({"service":s,"env":e})

    g=DependencyGraph()
    crawl_service_configs(g,configs);crawl_gateway(g,routes);crawl_queues(g,topics);crawl_db(g,tables);crawl_env(g,env)
    return g,{"configs":configs,"routes":routes,"topics":topics,"tables":tables,"deployments":env}

if __name__=="__main__":
    g,data=build_fixture()
    print(json.dumps({"nodes":len(g.nodes),"edges":len(g.edges)},indent=2))
